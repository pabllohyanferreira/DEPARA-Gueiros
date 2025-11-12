import socket
import os
import json
import time
import logging
import threading
from typing import Optional

from config_watcher import ConfigWatcher

class FileSyncClient:
    def __init__(self, config_file='config.json'):
        self.config_file = os.path.abspath(config_file)
        self.reload_event = threading.Event()
        self._watcher: Optional[ConfigWatcher] = None

        self.server_host = ''
        self.server_port = 0
        self.watch_folder = ''
        self.auth_token = ''
        self.ignore_patterns = []
        self.log_file = ''

        self.socket = None
        self.is_connected = False
        self.sent_files = {}  # Armazena arquivos já enviados com timestamp

        self._load_config()
        self._setup_logging(force=True)

        self.logger.info("Configuração carregada com sucesso")

        if not os.path.exists(self.watch_folder):
            os.makedirs(self.watch_folder)
            self.logger.info(f"Pasta criada: {self.watch_folder}")

        self._start_config_watcher()

    def _load_config(self):
        """Carrega informações de configuração a partir do config.json."""
        with open(self.config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)

        client_config = config['client']
        self.server_host = client_config['server_host']
        self.server_port = client_config['server_port']
        self.watch_folder = client_config['watch_folder']
        self.auth_token = client_config['auth_token']
        self.ignore_patterns = client_config['ignore_patterns']
        self.log_file = client_config['log_file']
        self.config_mtime = os.path.getmtime(self.config_file)

    def _start_config_watcher(self):
        """Inicia observador do arquivo de configuração."""
        if self._watcher:
            return
        self._watcher = ConfigWatcher(self.config_file, self._on_config_change)
        self._watcher.start()
    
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
        """Callback chamado quando o arquivo de configuração é modificado."""
        if self.reload_event.is_set():
            return
        try:
            self.logger.warning("config.json modificado; recarregando configurações em breve.")
        except Exception:
            pass
        self.reload_event.set()

    def _apply_config_update(self):
        """Recarrega a configuração quando detectado um novo config.json."""
        if not self.reload_event.is_set():
            return

        self.reload_event.clear()

        old_watch_folder = self.watch_folder
        old_log_file = self.log_file
        old_server = (self.server_host, self.server_port)

        self.logger.warning("Recarregando configurações do cliente...")

        try:
            self._load_config()
        except Exception as exc:
            self.logger.error(f"Erro ao recarregar config.json: {exc}")
            # Tenta novamente no próximo ciclo
            self.reload_event.set()
            return

        if self.log_file != old_log_file:
            self._setup_logging(force=True)
            self.logger.info(f"Arquivo de log atualizado para {self.log_file}")

        if not os.path.exists(self.watch_folder):
            os.makedirs(self.watch_folder)
            self.logger.info(f"Pasta criada: {self.watch_folder}")

        if self.watch_folder != old_watch_folder:
            self.sent_files.clear()
            self.logger.info("Pasta monitorada alterada; histórico de arquivos enviados foi reiniciado.")

        if (self.server_host, self.server_port) != old_server or self.is_connected:
            self.logger.info("Encerrando conexão atual para aplicar novas configurações de servidor.")
            self.disconnect()
    
    def _should_ignore(self, filename):
        """Verifica se deve ignorar arquivo"""
        filename_lower = filename.lower()
        for pattern in self.ignore_patterns:
            pattern_lower = pattern.lower()
            if pattern_lower.startswith('*'):
                # Padrão que termina com algo específico
                if filename_lower.endswith(pattern_lower[1:]):
                    return True
            elif pattern_lower.endswith('*'):
                # Padrão que começa com algo específico
                if filename_lower.startswith(pattern_lower[:-1]):
                    return True
            else:
                # Padrão exato
                if pattern_lower == filename_lower:
                    return True
        return False
    
    def _get_file_signature(self, filepath):
        """Retorna assinatura do arquivo (caminho + tamanho + modificação)"""
        try:
            stat = os.stat(filepath)
            return f"{filepath}_{stat.st_size}_{stat.st_mtime}"
        except:
            return None
    
    def connect(self):
        """Conecta ao servidor"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10)
            self.socket.connect((self.server_host, self.server_port))
            
            # Autenticação
            token_data = self.auth_token.encode('utf-8')
            token_length = len(token_data).to_bytes(4, 'big')
            self.socket.send(token_length + token_data)
            
            response = self.socket.recv(2)
            if response == b'OK':
                self.socket.settimeout(None)
                self.is_connected = True
                self.logger.info(f"✅ Conectado ao servidor {self.server_host}:{self.server_port}")
                return True
            else:
                self.logger.error("❌ Autenticação falhou")
                self.socket.close()
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao conectar: {e}")
            if self.socket:
                self.socket.close()
            self.socket = None
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Desconecta"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.socket = None
        self.is_connected = False
    
    def send_file(self, filepath):
        """Envia arquivo para servidor"""
        try:
            # Lê arquivo
            with open(filepath, 'rb') as f:
                file_data = f.read()
            
            # Caminho relativo
            relative_path = os.path.relpath(filepath, self.watch_folder)
            
            # Obtém data de criação do arquivo
            file_stat = os.stat(filepath)
            file_creation_time = file_stat.st_ctime
            
            # Prepara cabeçalho
            header = {
                'filepath': relative_path,
                'filesize': len(file_data),
                'creation_time': file_creation_time
            }
            
            # Envia cabeçalho
            header_json = json.dumps(header).encode('utf-8')
            header_size = len(header_json).to_bytes(4, 'big')
            self.socket.send(header_size + header_json)
            
            # Envia arquivo
            self.socket.send(file_data)
            
            # Aguarda confirmação
            response = self.socket.recv(2)
            if response == b'OK':
                self.logger.info(f"📤 Enviado: {relative_path} ({len(file_data)} bytes)")
                return True
            else:
                self.logger.error(f"❌ Erro ao enviar: {relative_path}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao enviar {filepath}: {e}")
            self.disconnect()
            return False
    
    def scan_and_sync(self):
        """Varre pasta e sincroniza arquivos novos ou modificados"""
        self._apply_config_update()

        if not os.path.exists(self.watch_folder):
            self.logger.warning(f"Pasta não existe: {self.watch_folder}")
            return

        if self.reload_event.is_set():
            return
        
        # Conecta se não estiver conectado
        if not self.is_connected:
            if not self.connect():
                return
        
        try:
            files_to_sync = []
            
            # Primeiro, coleta todos os arquivos que precisam ser sincronizados
            for root, dirs, files in os.walk(self.watch_folder):
                for filename in files:
                    # Ignora arquivos temporários
                    if self._should_ignore(filename):
                        continue
                    
                    filepath = os.path.join(root, filename)
                    
                    # Verifica se arquivo é novo ou foi modificado
                    signature = self._get_file_signature(filepath)
                    if signature and signature not in self.sent_files:
                        files_to_sync.append(filepath)
            
            # Sincroniza arquivos coletados
            for filepath in files_to_sync:
                if self.reload_event.is_set():
                    break
                signature = self._get_file_signature(filepath)
                if self.send_file(filepath):
                    self.sent_files[signature] = time.time()
                time.sleep(0.05)  # Pequena pausa entre envios
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao varrer pasta: {e}")
            self.disconnect()
    
    def run(self):
        """Loop principal - Verifica e sincroniza a cada 3 segundos"""
        self._apply_config_update()

        self.logger.info("=" * 60)
        self.logger.info("🔄 CLIENTE INICIADO")
        self.logger.info("=" * 60)
        self.logger.info(f"📁 Pasta: {os.path.abspath(self.watch_folder)}")
        self.logger.info(f"🌐 Servidor: {self.server_host}:{self.server_port}")
        self.logger.info(f"⏱️ Verificação: A cada 3 segundos")
        self.logger.info("=" * 60)
        
        sync_count = 0
        
        # Loop infinito
        while True:
            self._apply_config_update()
            try:
                sync_count += 1
                self.logger.info(f"🔍 Verificação #{sync_count} - Verificando arquivos...")
                
                files_before = len(self.sent_files)
                self.scan_and_sync()
                files_after = len(self.sent_files)
                
                if files_after > files_before:
                    self.logger.info(f"✅ {files_after - files_before} arquivo(s) sincronizado(s)")

                time.sleep(3)  # Aguarda 3 segundos
                
            except KeyboardInterrupt:
                self.logger.info("🛑 Cliente encerrado pelo usuário")
                break
            except Exception as e:
                self.logger.error(f"❌ Erro: {e}")
                time.sleep(3)

def main():
    client = FileSyncClient()
    client.run()

if __name__ == '__main__':
    main()
