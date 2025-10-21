import socket
import os
import json
import time
import logging
import hashlib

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
        self.sent_files = {}  # Armazena arquivos já enviados com timestamp
        
        # Configura logging
        self._setup_logging()
        
        # Cria pasta
        if not os.path.exists(self.watch_folder):
            os.makedirs(self.watch_folder)
            self.logger.info(f"Pasta criada: {self.watch_folder}")
    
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
    
    def _should_ignore(self, filename):
        """Verifica se deve ignorar arquivo"""
        for pattern in self.ignore_patterns:
            if pattern.replace('*', '') in filename:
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
            
            # Prepara cabeçalho
            header = {
                'filepath': relative_path,
                'filesize': len(file_data)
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
        if not os.path.exists(self.watch_folder):
            return
        
        # Conecta se não estiver conectado
        if not self.is_connected:
            if not self.connect():
                return
        
        try:
            # Varre todos os arquivos
            for root, dirs, files in os.walk(self.watch_folder):
                for filename in files:
                    # Ignora arquivos temporários
                    if self._should_ignore(filename):
                        continue
                    
                    filepath = os.path.join(root, filename)
                    
                    # Verifica se arquivo é novo ou foi modificado
                    signature = self._get_file_signature(filepath)
                    if signature and signature not in self.sent_files:
                        # Arquivo novo ou modificado
                        if self.send_file(filepath):
                            self.sent_files[signature] = time.time()
                        time.sleep(0.1)
                        
        except Exception as e:
            self.logger.error(f"❌ Erro ao varrer pasta: {e}")
    
    def run(self):
        """Loop principal - Verifica e sincroniza a cada 3 segundos"""
        self.logger.info("=" * 60)
        self.logger.info("🔄 CLIENTE INICIADO")
        self.logger.info("=" * 60)
        self.logger.info(f"📁 Pasta: {os.path.abspath(self.watch_folder)}")
        self.logger.info(f"🌐 Servidor: {self.server_host}:{self.server_port}")
        self.logger.info(f"⏱️ Verificação: A cada 3 segundos")
        self.logger.info("=" * 60)
        
        # Loop infinito
        while True:
            try:
                self.logger.info("🔍 Verificando arquivos...")
                self.scan_and_sync()
                time.sleep(3)  # Aguarda 3 segundos
                
            except Exception as e:
                self.logger.error(f"❌ Erro: {e}")
                time.sleep(3)

def main():
    client = FileSyncClient()
    client.run()

if __name__ == '__main__':
    main()
