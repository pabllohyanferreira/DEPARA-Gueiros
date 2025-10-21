import socket
import os
import json
import time
import logging
import hashlib
import fnmatch
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class FileSyncClient:
    def __init__(self, config_file='config.json'):
        # Carrega configurações
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        self.server_host = config['client']['server_host']
        self.server_port = config['client']['server_port']
        self.watch_folder = config['client']['watch_folder']
        self.auth_token = config['client']['auth_token']
        self.reconnect_interval = config['client']['reconnect_interval']
        self.ignore_patterns = config['client']['ignore_patterns']
        self.log_file = config['client']['log_file']
        
        self.socket = None
        self.is_connected = False
        self.pending_files = []
        
        # Configura logging
        self._setup_logging()
        
        # Cria a pasta de monitoramento se não existir
        if not os.path.exists(self.watch_folder):
            os.makedirs(self.watch_folder)
            self.logger.info(f"Pasta criada: {self.watch_folder}")
    
    def _setup_logging(self):
        """Configura o sistema de logs"""
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _should_ignore(self, filepath):
        """Verifica se o arquivo deve ser ignorado"""
        filename = os.path.basename(filepath)
        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return True
        return False
    
    def _calculate_hash(self, filepath):
        """Calcula hash MD5 do arquivo"""
        hash_md5 = hashlib.md5()
        try:
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            self.logger.error(f"Erro ao calcular hash de {filepath}: {e}")
            return ""
    
    def connect(self):
        """Conecta ao servidor com autenticação"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10)
            self.socket.connect((self.server_host, self.server_port))
            
            # Envia token de autenticação
            token_data = self.auth_token.encode('utf-8')
            token_length = len(token_data).to_bytes(4, 'big')
            self.socket.send(token_length + token_data)
            
            # Aguarda resposta
            response = self.socket.recv(4)
            if response == b'OK':
                self.socket.settimeout(None)
                self.is_connected = True
                self.logger.info(f"Conectado e autenticado no servidor {self.server_host}:{self.server_port}")
                return True
            else:
                self.logger.error("Autenticação falhou")
                self.socket.close()
                self.socket = None
                return False
                
        except Exception as e:
            self.logger.error(f"Erro ao conectar: {e}")
            self.socket = None
            self.is_connected = False
            return False
    
    def disconnect(self):
        """Desconecta do servidor"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None
            self.is_connected = False
            self.logger.info("Desconectado do servidor")
    
    def send_file(self, filepath, action='CREATE'):
        """Envia arquivo para o servidor"""
        # Verifica se deve ignorar
        if self._should_ignore(filepath):
            self.logger.debug(f"Arquivo ignorado: {filepath}")
            return True
        
        # Tenta conectar se não estiver conectado
        if not self.is_connected:
            if not self.connect():
                self.pending_files.append((filepath, action))
                self.logger.warning(f"Arquivo adicionado à fila de pendentes: {filepath}")
                return False
        
        try:
            # Caminho relativo ao diretório monitorado
            relative_path = os.path.relpath(filepath, self.watch_folder)
            
            # Prepara o cabeçalho
            header = {
                'action': action,
                'filepath': relative_path,
                'filesize': 0,
                'hash': ''
            }
            
            # Se for criação ou modificação, lê o arquivo
            if action in ['CREATE', 'MODIFY'] and os.path.isfile(filepath):
                header['filesize'] = os.path.getsize(filepath)
                header['hash'] = self._calculate_hash(filepath)
            
            # Envia cabeçalho
            header_data = json.dumps(header).encode('utf-8')
            header_size = len(header_data).to_bytes(4, 'big')
            self.socket.send(header_size + header_data)
            
            # Envia conteúdo do arquivo se necessário
            if action in ['CREATE', 'MODIFY'] and os.path.isfile(filepath):
                with open(filepath, 'rb') as f:
                    sent_bytes = 0
                    while True:
                        chunk = f.read(4096)
                        if not chunk:
                            break
                        self.socket.send(chunk)
                        sent_bytes += len(chunk)
                
                self.logger.info(f"Enviado: {relative_path} ({header['filesize']} bytes)")
            elif action == 'DELETE':
                self.logger.info(f"Solicitada exclusão: {relative_path}")
            
            # Aguarda confirmação
            response = self.socket.recv(10)
            if response == b'OK':
                return True
            else:
                self.logger.error(f"Erro do servidor ao processar {relative_path}: {response.decode()}")
                return False
            
        except Exception as e:
            self.logger.error(f"Erro ao enviar arquivo {filepath}: {e}")
            self.disconnect()
            self.pending_files.append((filepath, action))
            return False
    
    def process_pending_files(self):
        """Processa arquivos pendentes na fila"""
        if not self.pending_files:
            return
        
        self.logger.info(f"Processando {len(self.pending_files)} arquivos pendentes...")
        
        processed = []
        for filepath, action in self.pending_files[:]:
            if self.send_file(filepath, action):
                processed.append((filepath, action))
        
        # Remove arquivos processados
        for item in processed:
            self.pending_files.remove(item)
        
        if processed:
            self.logger.info(f"{len(processed)} arquivos pendentes sincronizados")
    
    def sync_initial_files(self):
        """Sincroniza arquivos existentes na pasta"""
        self.logger.info("Iniciando sincronização inicial...")
        
        file_count = 0
        for root, dirs, files in os.walk(self.watch_folder):
            for file in files:
                filepath = os.path.join(root, file)
                if not self._should_ignore(filepath):
                    self.send_file(filepath, 'CREATE')
                    file_count += 1
                    time.sleep(0.05)
        
        self.logger.info(f"Sincronização inicial completa! {file_count} arquivos processados")
    
    def check_for_new_files(self):
        """Verifica arquivos novos (backup do watchdog)"""
        if not os.path.exists(self.watch_folder):
            return
        
        try:
            current_files = set()
            for root, dirs, files in os.walk(self.watch_folder):
                for file in files:
                    filepath = os.path.join(root, file)
                    if not self._should_ignore(filepath):
                        current_files.add(filepath)
            
            # Compara com arquivos já sincronizados
            if not hasattr(self, 'synced_files'):
                self.synced_files = current_files.copy()
                return
            
            # Encontra arquivos novos
            new_files = current_files - self.synced_files
            for filepath in new_files:
                self.logger.info(f"📁 Arquivo novo detectado (verificação): {filepath}")
                self.send_file(filepath, 'CREATE')
                time.sleep(0.1)
            
            # Atualiza lista de arquivos sincronizados
            self.synced_files = current_files.copy()
            
        except Exception as e:
            self.logger.error(f"Erro ao verificar arquivos novos: {e}")
    
    def run(self):
        """Loop principal do cliente"""
        self.logger.info("=" * 60)
        self.logger.info("🔄 CLIENTE DE SINCRONIZAÇÃO INICIADO")
        self.logger.info("=" * 60)
        self.logger.info(f"Pasta monitorada: {os.path.abspath(self.watch_folder)}")
        self.logger.info(f"Servidor: {self.server_host}:{self.server_port}")
        self.logger.info(f"Intervalo de reconexão: {self.reconnect_interval} segundos")
        self.logger.info("=" * 60)
        
        # Tenta conectar
        if not self.connect():
            self.logger.warning("Não foi possível conectar ao servidor. Tentando novamente em background...")
        
        # Sincroniza arquivos existentes
        if self.is_connected:
            self.sync_initial_files()
        
        # Configura o monitoramento
        event_handler = FileChangeHandler(self)
        observer = Observer()
        observer.schedule(event_handler, self.watch_folder, recursive=True)
        observer.start()
        
        self.logger.info("Monitoramento ativo. Aguardando alterações...")
        self.logger.info(f"📁 Pasta monitorada: {os.path.abspath(self.watch_folder)}")
        self.logger.info(f"👀 Watchdog iniciado: {observer.is_alive()}")
        
        try:
            # Loop infinito de verificação constante
            while True:
                # Tenta reconectar se desconectado
                if not self.is_connected:
                    self.logger.info("Tentando reconectar...")
                    if self.connect():
                        self.process_pending_files()
                    time.sleep(self.reconnect_interval)
                    continue
                
                # Verifica arquivos novos constantemente (a cada 1 segundo)
                self.check_for_new_files()
                
                # Pequena pausa para não sobrecarregar o sistema
                time.sleep(1)
                
        except KeyboardInterrupt:
            self.logger.info("Cliente encerrado pelo usuário")
            observer.stop()
        except Exception as e:
            self.logger.error(f"Erro no cliente: {e}")
            observer.stop()
        
        observer.join()
        self.disconnect()
        self.logger.info("Cliente finalizado")

class FileChangeHandler(FileSystemEventHandler):
    def __init__(self, client):
        self.client = client
        self.last_modified = {}
    
    def on_created(self, event):
        if not event.is_directory:
            self.client.logger.info(f"📁 Novo arquivo detectado: {event.src_path}")
            time.sleep(0.2)  # Aguarda o arquivo ser completamente criado
            self.client.send_file(event.src_path, 'CREATE')
    
    def on_modified(self, event):
        if not event.is_directory:
            # Evita envios duplicados
            current_time = time.time()
            last_time = self.last_modified.get(event.src_path, 0)
            
            if current_time - last_time > 2:  # 2 segundos de cooldown
                self.client.logger.info(f"📝 Arquivo modificado: {event.src_path}")
                self.last_modified[event.src_path] = current_time
                time.sleep(0.2)
                self.client.send_file(event.src_path, 'MODIFY')
    
    def on_deleted(self, event):
        if not event.is_directory:
            self.client.logger.info(f"🗑️ Arquivo deletado: {event.src_path}")
            self.client.send_file(event.src_path, 'DELETE')

def main():
    try:
        client = FileSyncClient()
        client.run()
    except Exception as e:
        logging.error(f"Erro ao iniciar cliente: {e}")
        raise

if __name__ == '__main__':
    main()
