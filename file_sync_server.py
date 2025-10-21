import socket
import os
import json
import time
import threading
import logging
import hashlib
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
        self.max_file_size = config['server']['max_file_size_mb'] * 1024 * 1024
        self.allowed_extensions = config['server']['allowed_extensions']
        self.log_file = config['server']['log_file']
        
        # Configura logging
        self._setup_logging()
        
        # Cria a pasta de sincronização se não existir
        if not os.path.exists(self.sync_folder):
            os.makedirs(self.sync_folder)
            self.logger.info(f"Pasta criada: {self.sync_folder}")
        
        self.active_clients = 0
        self.total_files_received = 0
        self.total_bytes_received = 0
    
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
    
    def _verify_auth(self, client_socket):
        """Verifica autenticação do cliente"""
        try:
            # Recebe token do cliente
            token_length = int.from_bytes(client_socket.recv(4), 'big')
            token = client_socket.recv(token_length).decode('utf-8')
            
            if token == self.auth_token:
                client_socket.send(b'OK')
                return True
            else:
                client_socket.send(b'FAIL')
                self.logger.warning("Tentativa de conexão com token inválido")
                return False
        except Exception as e:
            self.logger.error(f"Erro na autenticação: {e}")
            return False
    
    def _is_allowed_file(self, filepath):
        """Verifica se a extensão do arquivo é permitida"""
        if not self.allowed_extensions:
            return True
        
        ext = os.path.splitext(filepath)[1][1:].lower()
        return ext in self.allowed_extensions
    
    def _calculate_hash(self, filepath):
        """Calcula hash MD5 do arquivo"""
        hash_md5 = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def handle_client(self, client_socket, address):
        self.logger.info(f"Cliente conectado: {address}")
        self.active_clients += 1
        
        try:
            # Autenticação
            if not self._verify_auth(client_socket):
                self.logger.warning(f"Autenticação falhou para {address}")
                return
            
            self.logger.info(f"Cliente autenticado: {address}")
            
            while True:
                # Recebe o cabeçalho com informações do arquivo
                header_size = client_socket.recv(4)
                if not header_size:
                    break
                
                header_length = int.from_bytes(header_size, 'big')
                header_data = client_socket.recv(header_length).decode('utf-8')
                header = json.loads(header_data)
                
                action = header.get('action')
                filepath = header.get('filepath')
                filesize = header.get('filesize', 0)
                file_hash = header.get('hash', '')
                
                # Validações
                if filesize > self.max_file_size:
                    self.logger.warning(f"Arquivo muito grande rejeitado: {filepath} ({filesize} bytes)")
                    client_socket.send(b'SIZE_ERROR')
                    continue
                
                if not self._is_allowed_file(filepath):
                    self.logger.warning(f"Extensão não permitida: {filepath}")
                    client_socket.send(b'EXT_ERROR')
                    continue
                
                # Caminho completo no servidor
                full_path = os.path.join(self.sync_folder, filepath)
                
                if action == 'CREATE' or action == 'MODIFY':
                    # Cria diretórios se necessário
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)
                    
                    # Recebe e salva o arquivo
                    with open(full_path, 'wb') as f:
                        received = 0
                        while received < filesize:
                            chunk = client_socket.recv(min(4096, filesize - received))
                            if not chunk:
                                break
                            f.write(chunk)
                            received += len(chunk)
                    
                    # Verifica integridade
                    received_hash = self._calculate_hash(full_path)
                    if file_hash and received_hash != file_hash:
                        self.logger.error(f"Hash não corresponde para {filepath}")
                        client_socket.send(b'HASH_ERROR')
                        os.remove(full_path)
                        continue
                    
                    self.logger.info(f"Arquivo recebido: {filepath} ({filesize} bytes) de {address}")
                    self.total_files_received += 1
                    self.total_bytes_received += filesize
                
                elif action == 'DELETE':
                    if os.path.exists(full_path):
                        if os.path.isfile(full_path):
                            os.remove(full_path)
                            self.logger.info(f"Arquivo deletado: {filepath}")
                        elif os.path.isdir(full_path):
                            os.rmdir(full_path)
                            self.logger.info(f"Diretório deletado: {filepath}")
                
                # Envia confirmação
                client_socket.send(b'OK')
                
        except Exception as e:
            self.logger.error(f"Erro ao processar cliente {address}: {e}")
        finally:
            client_socket.close()
            self.active_clients -= 1
            self.logger.info(f"Cliente desconectado: {address}")
            self.logger.info(f"Estatísticas - Clientes ativos: {self.active_clients}, "
                           f"Total de arquivos: {self.total_files_received}, "
                           f"Total de dados: {self.total_bytes_received / (1024*1024):.2f} MB")
    
    def start(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(5)
        server_socket.settimeout(5.0)  # Timeout de 5 segundos para verificações periódicas
        
        self.logger.info("=" * 60)
        self.logger.info("🚀 SERVIDOR DE SINCRONIZAÇÃO INICIADO")
        self.logger.info("=" * 60)
        self.logger.info(f"Endereço: {self.host}:{self.port}")
        self.logger.info(f"Pasta de sincronização: {os.path.abspath(self.sync_folder)}")
        self.logger.info(f"Tamanho máximo de arquivo: {self.max_file_size / (1024*1024)} MB")
        self.logger.info(f"Extensões permitidas: {', '.join(self.allowed_extensions)}")
        self.logger.info("Aguardando conexões...")
        self.logger.info("=" * 60)
        
        last_status_log = time.time()
        
        try:
            while True:
                try:
                    # Tenta aceitar conexão com timeout de 5 segundos
                    client_socket, address = server_socket.accept()
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                except socket.timeout:
                    # Timeout - verifica status e continua
                    current_time = time.time()
                    if current_time - last_status_log >= 5:
                        self.logger.info(f"💚 Servidor ativo - Clientes conectados: {self.active_clients} | "
                                       f"Arquivos recebidos: {self.total_files_received} | "
                                       f"Dados transferidos: {self.total_bytes_received / (1024*1024):.2f} MB")
                        last_status_log = current_time
                    continue
        except KeyboardInterrupt:
            self.logger.info("Servidor encerrado pelo usuário")
        except Exception as e:
            self.logger.error(f"Erro no servidor: {e}")
        finally:
            server_socket.close()
            self.logger.info("Servidor finalizado")

def main():
    try:
        server = FileSyncServer()
        server.start()
    except Exception as e:
        logging.error(f"Erro ao iniciar servidor: {e}")
        raise

if __name__ == '__main__':
    main()
