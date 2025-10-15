"""
Script de teste para verificar conectividade entre cliente e servidor
Execute este script para diagnosticar problemas de conexão
"""
import socket
import json
import sys

def load_config():
    """Carrega configurações"""
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Erro ao ler config.json: {e}")
        return None

def test_server_listening(host, port):
    """Testa se o servidor está escutando na porta"""
    print(f"\n🔍 Testando se o servidor está escutando em {host}:{port}...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            print(f"✅ Servidor está acessível!")
            return True
        else:
            print(f"❌ Não foi possível conectar ao servidor")
            print(f"   Código de erro: {result}")
            return False
    except Exception as e:
        print(f"❌ Erro ao testar conexão: {e}")
        return False

def test_authentication(host, port, token):
    """Testa autenticação com o servidor"""
    print(f"\n🔐 Testando autenticação...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect((host, port))
        
        # Envia token
        token_data = token.encode('utf-8')
        token_length = len(token_data).to_bytes(4, 'big')
        sock.send(token_length + token_data)
        
        # Recebe resposta
        response = sock.recv(4)
        sock.close()
        
        if response == b'OK':
            print(f"✅ Autenticação bem-sucedida!")
            return True
        else:
            print(f"❌ Autenticação falhou!")
            print(f"   Resposta do servidor: {response}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao testar autenticação: {e}")
        return False

def test_dns_resolution(host):
    """Testa resolução de DNS"""
    print(f"\n🌐 Testando resolução de DNS para {host}...")
    try:
        ip = socket.gethostbyname(host)
        print(f"✅ Resolvido para: {ip}")
        return ip
    except Exception as e:
        print(f"❌ Erro ao resolver DNS: {e}")
        return None

def main():
    print("=" * 70)
    print("🔧 DIAGNÓSTICO DE CONEXÃO - SISTEMA DE SINCRONIZAÇÃO")
    print("=" * 70)
    
    # Carrega configurações
    config = load_config()
    if not config:
        return
    
    # Determina se é teste de servidor ou cliente
    print("\nEscolha o teste:")
    print("1 - Testar como SERVIDOR (verifica se está escutando)")
    print("2 - Testar como CLIENTE (tenta conectar ao servidor)")
    
    choice = input("\nDigite 1 ou 2: ").strip()
    
    if choice == '1':
        # Teste de servidor
        host = config['server']['host']
        port = config['server']['port']
        
        print(f"\n📋 Configuração do SERVIDOR:")
        print(f"   Host: {host}")
        print(f"   Porta: {port}")
        print(f"   Pasta: {config['server']['sync_folder']}")
        
        # Verifica se pode criar um socket na porta
        print(f"\n🔍 Verificando se a porta {port} está disponível...")
        try:
            test_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            test_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            test_sock.bind((host, port))
            test_sock.close()
            print(f"✅ Porta {port} está disponível para uso")
        except Exception as e:
            print(f"⚠️  Porta {port} já está em uso ou não pode ser usada")
            print(f"   Erro: {e}")
        
        print("\n💡 Dicas:")
        print("   - Certifique-se que o firewall permite conexões na porta", port)
        print("   - Execute 'ipconfig' para ver seu IP local")
        print("   - Configure o IP encontrado no cliente")
        
    elif choice == '2':
        # Teste de cliente
        host = config['client']['server_host']
        port = config['client']['server_port']
        token = config['client']['auth_token']
        
        print(f"\n📋 Configuração do CLIENTE:")
        print(f"   Servidor: {host}:{port}")
        print(f"   Pasta: {config['client']['watch_folder']}")
        print(f"   Token: {'*' * len(token)}")
        
        # Testa resolução DNS
        resolved_ip = test_dns_resolution(host)
        
        # Testa conexão básica
        if test_server_listening(host, port):
            # Testa autenticação
            test_authentication(host, port, token)
        
        print("\n💡 Dicas:")
        print("   - Verifique se o servidor está rodando")
        print("   - Confirme o IP do servidor com 'ipconfig' no servidor")
        print("   - Teste ping: ping", host)
        print("   - Verifique se o firewall do servidor permite a porta", port)
        print("   - Confirme que o auth_token é o mesmo no servidor e cliente")
    
    else:
        print("❌ Opção inválida!")
    
    print("\n" + "=" * 70)
    print("Teste concluído!")
    print("=" * 70)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTeste cancelado pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
    
    input("\nPressione Enter para sair...")

