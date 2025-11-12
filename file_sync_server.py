import socket
import os
import json
import time
import threading
import logging
import subprocess
from typing import Optional

from config_watcher import ConfigWatcher

class FileSyncServer:
    def __init__(self, config_file='config.json'):
        self.config_file = os.path.abspath(config_file)
        self.reload_event = threading.Event()
        self._watcher: Optional[ConfigWatcher] = None
        self._server_socket: Optional[socket.socket] = None
        self._socket_needs_rebind = False

        self.host = ''
        self.port = 0
        self.sync_folder = ''
        self.auth_token = ''
        self.log_file = ''

        self._load_config()
        self._setup_logging(force=True)

        # Cria a pasta de sincronização
        if not os.path.exists(self.sync_folder):
            os.makedirs(self.sync_folder)
            self.logger.info(f"Pasta criada: {self.sync_folder}")
        
        self.active_clients = {}
        self.total_files = 0
        self.radmin_clients = {}
        self._start_config_watcher()
        self.logger.info("Configuração do servidor carregada com sucesso")

    def _load_config(self):
        """Carrega informações do config.json."""
        with open(self.config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)

        server_config = config['server']
        self.host = server_config['host']
        self.port = server_config['port']
        self.sync_folder = server_config['sync_folder']
        self.auth_token = server_config['auth_token']
        self.log_file = server_config['log_file']
        self.config_mtime = os.path.getmtime(self.config_file)

    def _start_config_watcher(self):
        if self._watcher:
            return
        self._watcher = ConfigWatcher(self.config_file, self._on_config_change)
        self._watcher.start()

    def _create_server_socket(self) -> socket.socket:
        """Cria e configura o socket do servidor com os parâmetros atuais."""
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(5)
        server_socket.settimeout(5.0)
        self._server_socket = server_socket
        self._socket_needs_rebind = False
        self.logger.info(f"Socket de escuta ativo em {self.host}:{self.port}")
        return server_socket
    
    def _setup_logging(self, force: bool = False):
        """Configura logs"""
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file, encoding='utf-8'),
                logging.StreamHandler()
            ],
            force=force
        )
        self.logger = logging.getLogger(__name__)

    def _on_config_change(self):
        """Callback quando config.json é modificado."""
        if self.reload_event.is_set():
            return
        try:
            self.logger.warning("config.json modificado; recarregando configurações do servidor em breve.")
        except Exception:
            pass
        self.reload_event.set()

    def _apply_config_update(self):
        """Recarrega a configuração e ajusta recursos conforme necessário."""
        if not self.reload_event.is_set():
            return

        self.reload_event.clear()

        old_host = self.host
        old_port = self.port
        old_sync_folder = self.sync_folder
        old_log_file = self.log_file

        self.logger.warning("Recarregando configurações do servidor...")

        try:
            self._load_config()
        except Exception as exc:
            self.logger.error(f"Erro ao recarregar config.json: {exc}")
            # Tenta novamente no próximo ciclo.
            self.reload_event.set()
            return

        if self.log_file != old_log_file:
            self._setup_logging(force=True)
            self.logger.info(f"Arquivo de log atualizado para {self.log_file}")

        if not os.path.exists(self.sync_folder):
            os.makedirs(self.sync_folder)
            self.logger.info(f"Pasta criada: {self.sync_folder}")

        if self.sync_folder != old_sync_folder:
            self.logger.info("Pasta de sincronização alterada; novos arquivos serão salvos no novo destino.")

        if (self.host, self.port) != (old_host, old_port):
            self.logger.info("Host/porta alterados; reinicializando socket de escuta.")
            if self._server_socket:
                try:
                    self._server_socket.close()
                except Exception:
                    pass
                self._server_socket = None
            self._socket_needs_rebind = True
    
    def _get_radmin_clients(self):
        """Detecta clientes Radmin conectados"""
        try:
            # Executa comando para listar clientes Radmin
            result = subprocess.run(['radmin.exe', '/list'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                clients = []
                for line in result.stdout.split('\n'):
                    if 'Connected' in line and 'Client' in line:
                        # Extrai nome do cliente da linha
                        parts = line.split()
                        for i, part in enumerate(parts):
                            if 'Client' in part and i + 1 < len(parts):
                                client_name = parts[i + 1]
                                clients.append(client_name)
                return clients
        except Exception as e:
            self.logger.debug(f"Erro ao detectar Radmin: {e}")
        return []
    
    def _get_client_name_from_ip(self, client_ip):
        """Obtém nome do cliente Radmin baseado no IP"""
        try:
            # Tenta fazer lookup reverso do IP
            import socket
            try:
                hostname = socket.gethostbyaddr(client_ip)[0]
                return hostname
            except:
                return client_ip
        except:
            return client_ip
    
    def _create_client_folder(self, client_name):
        """Cria pasta específica para o cliente"""
        client_folder = os.path.join(self.sync_folder, client_name)
        if not os.path.exists(client_folder):
            os.makedirs(client_folder)
            self.logger.info(f"📁 Pasta criada para cliente: {client_name}")
        return client_folder
    
    def _get_month_folder(self, client_folder, creation_time):
        """Cria pasta do mês baseada na data de criação do arquivo"""
        from datetime import datetime
        creation_date = datetime.fromtimestamp(creation_time)
        file_month = creation_date.month
        month_folder = os.path.join(client_folder, f"mes_{file_month}")
        if not os.path.exists(month_folder):
            os.makedirs(month_folder)
            self.logger.info(f"📅 Pasta do mês criada: mes_{file_month}")
        return month_folder
    
    def _verify_auth(self, client_socket):
        """Verifica autenticação"""
        try:
            token_length = int.from_bytes(client_socket.recv(4), 'big')
            token = client_socket.recv(token_length).decode('utf-8')
            
            if token == self.auth_token:
                client_socket.send(b'OK')
                return True
            else:
                client_socket.send(b'FAIL')
                return False
        except:
            return False
    
    def handle_client(self, client_socket, address):
        """Processa cliente conectado"""
        client_ip = address[0]
        client_name = self._get_client_name_from_ip(client_ip)
        
        self.logger.info(f"✅ Cliente conectado: {client_name} ({address})")
        
        # Adiciona cliente à lista de ativos
        self.active_clients[client_ip] = {
            'name': client_name,
            'connected_at': time.time(),
            'files_received': 0
        }
        
        try:
            # Autenticação
            if not self._verify_auth(client_socket):
                self.logger.warning(f"❌ Autenticação falhou: {client_name}")
                return
            
            self.logger.info(f"🔐 Cliente autenticado: {client_name}")
            
            # Cria pasta específica para o cliente
            client_folder = self._create_client_folder(client_name)
            
            # Loop de recebimento de arquivos
            while True:
                if self.reload_event.is_set():
                    self.logger.debug(f"Atualização de configuração detectada; encerrando conexão com {client_name}.")
                    break
                # Recebe cabeçalho
                header_size_data = client_socket.recv(4)
                if not header_size_data:
                    break
                
                header_size = int.from_bytes(header_size_data, 'big')
                header_json = client_socket.recv(header_size).decode('utf-8')
                header = json.loads(header_json)
                
                filepath = header['filepath']
                filesize = header['filesize']
                creation_time = header.get('creation_time', time.time())  # Fallback para data atual se não fornecida
                
                # Cria pasta do mês baseada na data de criação do arquivo
                month_folder = self._get_month_folder(client_folder, creation_time)
                
                # Caminho completo dentro da pasta do mês
                full_path = os.path.join(month_folder, filepath)
                os.makedirs(os.path.dirname(full_path), exist_ok=True)
                
                # Recebe arquivo
                with open(full_path, 'wb') as f:
                    received = 0
                    while received < filesize:
                        chunk = client_socket.recv(min(4096, filesize - received))
                        if not chunk:
                            break
                        f.write(chunk)
                        received += len(chunk)
                
                self.total_files += 1
                self.active_clients[client_ip]['files_received'] += 1
                
                # Obtém o nome da pasta do mês para o log baseado na data de criação
                from datetime import datetime
                creation_date = datetime.fromtimestamp(creation_time)
                file_month = creation_date.month
                self.logger.info(f"📥 Recebido de {client_name} (mes_{file_month}): {filepath} ({filesize} bytes)")
                
                # Envia confirmação
                client_socket.send(b'OK')
                
        except Exception as e:
            self.logger.error(f"❌ Erro com cliente {client_name}: {e}")
        finally:
            client_socket.close()
            if client_ip in self.active_clients:
                del self.active_clients[client_ip]
            self.logger.info(f"❌ Cliente desconectado: {client_name}")
    
    def start(self):
        """Inicia servidor"""
        server_socket = self._create_server_socket()

        self.logger.info("=" * 60)
        self.logger.info("🚀 SERVIDOR INICIADO")
        self.logger.info("=" * 60)
        self.logger.info(f"📍 Endereço: {self.host}:{self.port}")
        self.logger.info(f"📁 Pasta: {os.path.abspath(self.sync_folder)}")
        self.logger.info("=" * 60)
        
        last_heartbeat = time.time()
        
        try:
            while True:
                self._apply_config_update()

                if self._socket_needs_rebind or self._server_socket is None:
                    server_socket = self._create_server_socket()
                    last_heartbeat = time.time()

                if self._server_socket is None:
                    time.sleep(1)
                    continue

                try:
                    client_socket, address = self._server_socket.accept()
                    if self.reload_event.is_set():
                        client_socket.close()
                        continue
                    thread = threading.Thread(target=self.handle_client, args=(client_socket, address))
                    thread.daemon = True
                    thread.start()
                except socket.timeout:
                    self._apply_config_update()
                    if self._socket_needs_rebind:
                        continue
                    # Heartbeat a cada 5 segundos
                    if time.time() - last_heartbeat >= 5:
                        # Detecta clientes Radmin
                        radmin_clients = self._get_radmin_clients()
                        active_count = len(self.active_clients)
                        
                        # Mostra informações dos clientes ativos
                        client_info = []
                        for ip, info in self.active_clients.items():
                            client_info.append(f"{info['name']}({info['files_received']} arquivos)")
                        
                        self.logger.info(f"💚 Ativo - Clientes conectados: {active_count} | Arquivos totais: {self.total_files}")
                        if client_info:
                            self.logger.info(f"📋 Clientes: {', '.join(client_info)}")
                        if radmin_clients:
                            self.logger.info(f"🔗 Radmin conectados: {', '.join(radmin_clients)}")
                        
                        last_heartbeat = time.time()
                    continue
                except OSError as exc:
                    self.logger.debug(f"Socket do servidor encerrado ou indisponível: {exc}")
                    self._socket_needs_rebind = True
                    continue
        except KeyboardInterrupt:
            self.logger.info("Servidor encerrado")
        finally:
            if self._server_socket:
                self._server_socket.close()
                self._server_socket = None

def main():
    server = FileSyncServer()
    server.start()

if __name__ == '__main__':
    main()
