# 🔄 Sistema de Sincronização de Arquivos - Serviço Windows

Sistema profissional de sincronização automática de arquivos entre empresa e contador, rodando como **Serviço do Windows** (inicia automaticamente com o sistema).

## 📋 Características

✅ **Sincronização em tempo real** - Detecta alterações instantaneamente  
✅ **Serviço do Windows** - Roda automaticamente em background  
✅ **Reconexão automática** - Reconecta automaticamente se a conexão cair  
✅ **Autenticação segura** - Token de autenticação para segurança  
✅ **Verificação de integridade** - Validação de arquivos por hash MD5  
✅ **Sistema de logs completo** - Registra todas as operações  
✅ **Filtros inteligentes** - Ignora arquivos temporários  
✅ **Fila de pendentes** - Guarda arquivos se servidor estiver offline  
✅ **Limite de tamanho** - Controla tamanho máximo de arquivos  
✅ **Extensões permitidas** - Filtra tipos de arquivo aceitos  

---

## 🚀 Instalação

### Pré-requisitos

1. **Python 3.7 ou superior** instalado
   - Download: https://www.python.org/downloads/
   - ⚠️ Durante a instalação, marque "Add Python to PATH"

2. **Permissões de Administrador** para instalar o serviço

---

## 📦 Estrutura de Arquivos

```
Gueiros/
├── config.json                      # Arquivo de configuração
├── file_sync_server.py             # Código do servidor
├── file_sync_client.py             # Código do cliente
├── server_service.py               # Wrapper para serviço (servidor)
├── client_service.py               # Wrapper para serviço (cliente)
├── requirements.txt                # Dependências Python
├── install_server_service.bat      # Instalar servidor como serviço
├── install_client_service.bat      # Instalar cliente como serviço
├── uninstall_server_service.bat    # Desinstalar servidor
├── uninstall_client_service.bat    # Desinstalar cliente
└── README.md                       # Este arquivo
```

---

## ⚙️ Configuração

### 1️⃣ Edite o arquivo `config.json`

```json
{
    "server": {
        "host": "0.0.0.0",              // Mantém assim (aceita todas as conexões)
        "port": 5555,                    // Porta de comunicação
        "sync_folder": "pasta_sincronizada",  // Onde os arquivos serão salvos
        "auth_token": "MUDE_ESTA_SENHA_123!",  // ⚠️ IMPORTANTE: Mude esta senha!
        "max_file_size_mb": 100,         // Tamanho máximo por arquivo (MB)
        "allowed_extensions": [...],     // Extensões permitidas
        "log_file": "logs/server.log"    // Arquivo de log
    },
    "client": {
        "server_host": "192.168.1.100",  // ⚠️ IP do servidor (contador)
        "server_port": 5555,             // Mesma porta do servidor
        "watch_folder": "pasta_para_sincronizar",  // Pasta a monitorar
        "auth_token": "MUDE_ESTA_SENHA_123!",  // ⚠️ Mesma senha do servidor!
        "reconnect_interval": 10,        // Intervalo de reconexão (segundos)
        "ignore_patterns": [...],        // Padrões de arquivos a ignorar
        "log_file": "logs/client.log"    // Arquivo de log
    }
}
```

### ⚠️ Configurações Obrigatórias

1. **Mude o `auth_token`** para uma senha forte (use a mesma no cliente e servidor)
2. **Configure o `server_host`** no cliente com o IP do computador do contador

---

## 🖥️ Instalação no Servidor (Contador)

### Passo 1: Configure o IP
1. Descubra o IP do computador do contador:
   - Abra o Prompt de Comando (cmd)
   - Digite: `ipconfig`
   - Anote o **IPv4** (ex: 192.168.1.100)

### Passo 2: Configure o Firewall
1. Abra o **Firewall do Windows com Segurança Avançada**
2. Clique em **Regras de Entrada** → **Nova Regra**
3. Tipo: **Porta**
4. Protocolo: **TCP**, Porta: **5555**
5. Ação: **Permitir a conexão**
6. Nome: **Sincronização de Arquivos**

### Passo 3: Instale o Serviço
1. Clique com botão direito em `install_server_service.bat`
2. Selecione **"Executar como administrador"**
3. Aguarde a conclusão

✅ **Pronto!** O servidor está rodando automaticamente.

---

## 💻 Instalação no Cliente (Empresa)

### Passo 1: Edite o config.json
1. Abra `config.json`
2. Em `client` → `server_host`, coloque o IP do contador
3. Certifique-se que o `auth_token` é o mesmo do servidor

### Passo 2: Instale o Serviço
1. Clique com botão direito em `install_client_service.bat`
2. Selecione **"Executar como administrador"**
3. Aguarde a conclusão

✅ **Pronto!** O cliente está monitorando e sincronizando automaticamente.

---

## 🔧 Gerenciamento dos Serviços

### Método 1: Via Scripts Batch

**Servidor:**
```batch
python server_service.py start      # Iniciar
python server_service.py stop       # Parar
python server_service.py restart    # Reiniciar
python server_service.py remove     # Desinstalar
```

**Cliente:**
```batch
python client_service.py start      # Iniciar
python client_service.py stop       # Parar
python client_service.py restart    # Reiniciar
python client_service.py remove     # Desinstalar
```

### Método 2: Via Gerenciador de Serviços

1. Pressione `Win + R`
2. Digite: `services.msc`
3. Procure por:
   - **"Servidor de Sincronização de Arquivos"**
   - **"Cliente de Sincronização de Arquivos"**
4. Clique com botão direito para gerenciar

---

## 📂 Uso do Sistema

### No Cliente (Empresa)

1. Coloque arquivos na pasta `pasta_para_sincronizar`
2. Os arquivos serão **automaticamente** enviados ao servidor
3. Modificações e exclusões também são sincronizadas

### No Servidor (Contador)

1. Os arquivos aparecem automaticamente em `pasta_sincronizada`
2. Organize como preferir - a estrutura de pastas é preservada

---

## 📊 Monitoramento

### Verificar Logs

**Servidor:** `logs/server.log`  
**Cliente:** `logs/client.log`

Os logs registram:
- Conexões e desconexões
- Arquivos enviados/recebidos
- Erros e avisos
- Estatísticas de uso

### Verificar Status do Serviço

1. Abra `services.msc`
2. Procure o serviço
3. Status deve estar: **"Em execução"**
4. Tipo de inicialização: **"Automático"**

---

## 🛡️ Segurança

### Boas Práticas

1. ✅ Use uma senha forte no `auth_token`
2. ✅ Configure o firewall corretamente
3. ✅ Use IP fixo para o servidor (ou configure no roteador)
4. ✅ Faça backup regular dos arquivos sincronizados
5. ✅ Monitore os logs regularmente

### Recomendação para Produção

Para maior segurança, considere:
- Usar VPN entre empresa e contador
- Implementar criptografia SSL/TLS
- Usar certificados digitais

---

## 🔍 Solução de Problemas

### Cliente não conecta ao servidor

1. Verifique se o servidor está rodando (`services.msc`)
2. Confirme o IP em `config.json` → `server_host`
3. Teste ping: `ping IP_DO_SERVIDOR`
4. Verifique o firewall do servidor
5. Confirme que a porta 5555 está liberada

### Arquivos não são sincronizados

1. Verifique os logs (`logs/client.log` e `logs/server.log`)
2. Confirme que o `auth_token` é o mesmo nos dois
3. Verifique a extensão do arquivo (se está em `allowed_extensions`)
4. Confirme que o arquivo não está em `ignore_patterns`
5. Verifique o tamanho (limite: `max_file_size_mb`)

### Serviço não inicia

1. Verifique se o Python está instalado: `python --version`
2. Reinstale as dependências: `pip install -r requirements.txt`
3. Execute como administrador
4. Verifique os logs do Windows (Event Viewer)

### Como ver logs do sistema

1. Pressione `Win + R`
2. Digite: `eventvwr.msc`
3. Vá em: **Logs do Windows** → **Aplicativo**
4. Procure por eventos do serviço

---

## 📝 Personalização

### Adicionar mais extensões permitidas

Edite `config.json` → `server` → `allowed_extensions`:
```json
"allowed_extensions": ["pdf", "xlsx", "docx", "jpg", "png", "zip"]
```

### Ignorar mais tipos de arquivo

Edite `config.json` → `client` → `ignore_patterns`:
```json
"ignore_patterns": ["*.tmp", "~$*", "*.bak", "desktop.ini"]
```

### Mudar intervalo de reconexão

Edite `config.json` → `client` → `reconnect_interval` (em segundos):
```json
"reconnect_interval": 30
```

---

## 📞 Suporte

### Informações úteis para diagnóstico:

1. Versão do Python: `python --version`
2. Status do serviço: `services.msc`
3. Logs: `logs/client.log` e `logs/server.log`
4. IP do servidor: `ipconfig`
5. Teste de conectividade: `ping IP_DO_SERVIDOR`

---

## 🔄 Atualizações

Para atualizar o sistema:

1. Pare os serviços
2. Substitua os arquivos `.py`
3. Execute: `pip install -r requirements.txt --upgrade`
4. Inicie os serviços novamente

---

## ⚠️ Avisos Importantes

1. Os serviços rodam com as permissões do sistema - tenha cuidado
2. Não delete os arquivos enquanto o serviço estiver rodando
3. Faça backup antes de atualizar
4. Teste em ambiente controlado antes de usar em produção
5. Monitore o espaço em disco no servidor

---

## 📄 Licença

Este sistema foi desenvolvido para uso corporativo interno.

---

## 🎯 Próximos Passos

Após a instalação:

1. ✅ Teste copiando um arquivo pequeno
2. ✅ Verifique se apareceu no servidor
3. ✅ Teste modificar e deletar
4. ✅ Configure backup dos arquivos sincronizados
5. ✅ Documente os procedimentos para sua equipe

---

**Desenvolvido para sincronização segura e automática de documentos entre empresa e contador.**

