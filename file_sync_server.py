import socket
import os
import json
import time
import threading
import logging
from datetime import datetime

class FileSyncServer:
    def __init__(self, config_file='config.json'):
        # Carrega configurações
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        self.host = config['server']['host']
        self.port = config['server']['port']
        self.sync_folder = config['server']['sync_folder']
        self.auth_token = config['server']['auth_token']
        self.log_file = config['server']['log_file']
        
        # Configura logging
        self._setup_logging()
        
        # Cria a pasta de sincronização
        if not os.path.exists(self.sync_folder):
            os.makedirs(self.sync_folder)
            self.logger.info(f"Pasta criada: {self.sync_folder}")
        
        self.active_clients = 0
        self.total_files = 0
    
    def _setup_logging(self):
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
            ]
        )
        self.logger = logging.getLogger(__name__)
    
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
        self.logger.info(f"✅ Cliente conectado: {address}")
        self.active_clients += 1
        
        try:
            # Autenticação
            if not self._verify_auth(client_socket):
                self.logger.warning(f"❌ Autenticação falhou: {address}")
                return
            
            self.logger.info(f"🔐 Cliente autenticado: {address}")
            
            # Loop de recebimento de arquivos
            while True:
                # Recebe cabeçalho
                header_size_data = client_socket.recv(4)
                if not header_size_data:
                    break
                
                header_size = int.from_bytes(header_size_data, 'big')
                header_json = client_socket.recv(header_size).decode('utf-8')
                header = json.loads(header_json)
                
                filepath = header['filepath']
                filesize = header['filesize']
                
                # Caminho completo
                full_path = os.path.join(self.sync_folder, filepath)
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
                self.logger.info(f"📥 Recebido: {filepath} ({filesize} bytes) - Total: {self.total_files} arquivos")
                
                # Envia confirmação
                client_socket.send(b'OK')
                
        except Exception as e:
            self.logger.error(f"❌ Erro: {e}")
        finally:
            client_socket.close()
            self.active_clients -= 1
            self.logger.info(f"❌ Cliente desconectado: {address}")
    
    def start(self):
        """Inicia servidor"""
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(5)
        server_socket.settimeout(5.0)
        
        self.logger.info("=" * 60)
        self.logger.info("🚀 SERVIDOR INICIADO")
        self.logger.info("=" * 60)
        self.logger.info(f"📍 Endereço: {self.host}:{self.port}")
        self.logger.info(f"📁 Pasta: {os.path.abspath(self.sync_folder)}")
        self.logger.info("=" * 60)
        
        last_heartbeat = time.time()
        
        try:
            while True:
                try:
                    client_socket, address = server_socket.accept()
                    thread = threading.Thread(target=self.handle_client, args=(client_socket, address))
                    thread.daemon = True
                    thread.start()
                except socket.timeout:
                    # Heartbeat a cada 5 segundos
                    if time.time() - last_heartbeat >= 5:
                        self.logger.info(f"💚 Ativo - Clientes: {self.active_clients} | Arquivos: {self.total_files}")
                        last_heartbeat = time.time()
                    continue
        except KeyboardInterrupt:
            self.logger.info("Servidor encerrado")
        finally:
            server_socket.close()

def main():
    server = FileSyncServer()
    server.start()

if __name__ == '__main__':
    main()
