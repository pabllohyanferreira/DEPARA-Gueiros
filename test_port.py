"""
Script para testar se a porta está aberta e acessível pela internet
Execute este script no CLIENTE para testar se consegue alcançar o servidor
"""
import socket
import sys

def test_port(host, port, timeout=5):
    """Testa se uma porta está aberta e acessível"""
    print("=" * 70)
    print("🔍 TESTE DE PORTA ABERTA")
    print("=" * 70)
    print(f"\nTestando conexão com: {host}:{port}")
    print(f"Timeout: {timeout} segundos\n")
    
    try:
        # Cria socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        print("⏳ Tentando conectar...")
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            print(f"\n✅ SUCESSO! A porta {port} está ABERTA e ACESSÍVEL!")
            print(f"✅ Servidor {host} está alcançável")
            print("\n💡 Isso significa que:")
            print("   • Port forwarding está funcionando")
            print("   • Firewall está liberado")
            print("   • Servidor está escutando")
            return True
        else:
            print(f"\n❌ FALHA! A porta {port} está FECHADA ou INACESSÍVEL!")
            print(f"   Código de erro: {result}")
            print("\n💡 Possíveis causas:")
            print("   • Port forwarding não configurado")
            print("   • Firewall bloqueando a porta")
            print("   • Servidor não está rodando")
            print("   • IP ou porta incorretos")
            return False
            
    except socket.timeout:
        print(f"\n⏱️ TIMEOUT! Não foi possível conectar em {timeout} segundos")
        print("\n💡 Possíveis causas:")
        print("   • Servidor offline")
        print("   • IP público incorreto")
        print("   • Roteador bloqueando")
        print("   • Problemas de internet")
        return False
        
    except socket.gaierror:
        print(f"\n❌ ERRO! Não foi possível resolver o hostname: {host}")
        print("\n💡 Verifique:")
        print("   • Hostname/IP está correto?")
        print("   • Conexão com internet OK?")
        return False
        
    except Exception as e:
        print(f"\n❌ ERRO INESPERADO: {e}")
        return False

def main():
    print("\n🎯 Este script testa se o servidor está acessível pela internet\n")
    
    # Solicita informações
    host = input("Digite o IP público ou hostname do servidor: ").strip()
    
    if not host:
        print("❌ Hostname não pode estar vazio!")
        return
    
    try:
        port = int(input("Digite a porta (padrão 5555): ").strip() or "5555")
    except ValueError:
        print("❌ Porta inválida!")
        return
    
    print("\n" + "-" * 70)
    
    # Executa teste
    success = test_port(host, port)
    
    print("\n" + "=" * 70)
    
    if success:
        print("\n🎉 TUDO CERTO! Você pode prosseguir com a instalação do cliente.")
        print("\nPróximos passos:")
        print("1. Configure o config.json com este IP/hostname")
        print("2. Instale o serviço cliente")
        print("3. Teste a sincronização")
    else:
        print("\n🔧 CONFIGURE O SERVIDOR ANTES DE CONTINUAR!")
        print("\nPróximos passos:")
        print("1. Verifique se o servidor está rodando")
        print("2. Configure port forwarding no roteador")
        print("3. Libere a porta no firewall do servidor")
        print("4. Execute este teste novamente")
    
    print("\n" + "=" * 70)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Teste cancelado pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
    
    input("\nPressione Enter para sair...")

