# 🔄 Sistema de Sincronização de Arquivos - Serviço Windows

Sistema profissional de sincronização automática de arquivos entre empresa e contador, rodando como **Serviço do Windows** (inicia automaticamente com o sistema).

---

## ⚡ Instalação Rápida (10 minutos)

**🚀 [CLIQUE AQUI PARA GUIA DE INSTALAÇÃO RÁPIDA](INSTALACAO_RAPIDA.md)**

**Para quem tem pressa:** Siga o guia rápido com passo a passo simplificado.  
**Para entender tudo:** Continue lendo este README completo.

---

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

### 1️⃣ Configuração Detalhada do `config.json`

O arquivo `config.json` é o coração do sistema. Ele define como o servidor e cliente se comunicam.

#### 📋 **Estrutura Completa:**

```json
{
    "server": {
        "host": "0.0.0.0",                    // ✅ MANTENHA assim (aceita conexões de qualquer IP)
        "port": 5555,                         // 🔧 Porta de comunicação (pode mudar se necessário)
        "sync_folder": "pasta_sincronizada",  // 📁 Onde os arquivos recebidos serão salvos
        "auth_token": "SUA_SENHA_FORTE_AQUI", // 🔐 SENHA DE SEGURANÇA (mude obrigatoriamente!)
        "max_file_size_mb": 100,              // 📏 Tamanho máximo por arquivo (MB)
        "allowed_extensions": [               // 📄 Tipos de arquivo permitidos
            "pdf", "xlsx", "xls", "docx", "doc", 
            "xml", "txt", "zip", "rar", "jpg", "png"
        ],
        "log_file": "logs/server.log"         // 📝 Arquivo de log do servidor
    },
    "client": {
        "server_host": "192.168.1.100",       // 🌐 IP do servidor (MUDE para o IP real!)
        "server_port": 5555,                  // 🔧 Mesma porta do servidor
        "watch_folder": "pasta_para_sincronizar", // 👀 Pasta que será monitorada
        "auth_token": "SUA_SENHA_FORTE_AQUI", // 🔐 MESMA senha do servidor!
        "reconnect_interval": 10,             // ⏱️ Tempo para tentar reconectar (segundos)
        "ignore_patterns": [                  // 🚫 Arquivos que serão ignorados
            "*.tmp", "~$*", "*.temp", "*.log", 
            "Thumbs.db", ".DS_Store"
        ],
        "log_file": "logs/client.log"         // 📝 Arquivo de log do cliente
    }
}
```

#### 🔧 **Configurações por Cenário:**

##### **🏠 Rede Local (Mesmo WiFi/Rede):**
```json
"server_host": "192.168.1.100"  // IP local do servidor
```

##### **🌐 Internet com Radmin VPN:**
```json
"server_host": "26.26.26.26"    // IP do Radmin VPN
```

##### **☁️ Servidor na Nuvem:**
```json
"server_host": "200.100.50.25"  // IP público do servidor
```

#### ⚠️ **Configurações Obrigatórias:**

1. **🔐 Senha de Segurança:**
   - Mude `auth_token` para uma senha forte
   - **MESMA senha** no servidor e cliente
   - Exemplo: `"MinhaSenh@123!Segura"`

2. **🌐 IP do Servidor:**
   - No cliente, configure `server_host` com o IP correto
   - Pode ser IP local, VPN ou público

3. **📁 Pastas:**
   - `sync_folder`: Onde o servidor salva arquivos
   - `watch_folder`: Pasta que o cliente monitora

#### 🎯 **Exemplo Prático:**

**Servidor (Contador):**
```json
{
    "server": {
        "auth_token": "Contador2024!Seguro",
        "sync_folder": "C:\\Documentos_Clientes"
    }
}
```

**Cliente (Empresa):**
```json
{
    "client": {
        "server_host": "192.168.1.100",
        "auth_token": "Contador2024!Seguro",
        "watch_folder": "C:\\Documentos_Enviar"
    }
}
```

---

## 🌐 Configuração do Radmin VPN (Para Conexão pela Internet)

### 📋 **Quando usar Radmin VPN:**

- ✅ **Empresa e contador em locais diferentes**
- ✅ **Não estão na mesma rede local**
- ✅ **Quer conectar pela internet de forma segura**
- ✅ **Alternativa gratuita e fácil de configurar**

### 🚀 **Instalação do Radmin VPN:**

#### **Passo 1: Download**
1. Acesse: https://www.radmin-vpn.com/
2. Clique em **"Download Free"**
3. Baixe e instale em **ambos os computadores**

#### **Passo 2: Criar Rede**
1. **No computador do contador (servidor):**
   - Abra o Radmin VPN
   - Clique em **"Create Network"**
   - Digite um nome: `"Contador-Empresa"`
   - Crie uma senha forte
   - Anote o **ID da rede** (ex: `1234567890`)

#### **Passo 3: Conectar à Rede**
1. **No computador da empresa (cliente):**
   - Abra o Radmin VPN
   - Clique em **"Join Network"**
   - Digite o **ID da rede**
   - Digite a **senha**
   - Clique em **"Join"**

#### **Passo 4: Verificar Conexão**
1. **Em ambos os computadores:**
   - Verifique se aparecem os dois computadores na lista
   - Status deve estar **"Connected"**
   - Anote o **IP do Radmin** de cada computador

### 🔧 **Configuração do Sistema com Radmin VPN:**

#### **No Servidor (Contador):**
```json
{
    "server": {
        "host": "0.0.0.0",
        "port": 5555,
        "auth_token": "SuaSenhaSegura123!",
        "sync_folder": "pasta_sincronizada"
    }
}
```

#### **No Cliente (Empresa):**
```json
{
    "client": {
        "server_host": "26.26.26.26",  // ⚠️ IP do Radmin do servidor
        "server_port": 5555,
        "auth_token": "SuaSenhaSegura123!",  // ⚠️ MESMA senha
        "watch_folder": "pasta_para_sincronizar"
    }
}
```

### 🛡️ **Configuração do Firewall com Radmin VPN:**

#### **No Servidor:**
1. Abra **Firewall do Windows**
2. **Regras de Entrada** → **Nova Regra**
3. **Porta** → **TCP** → **5555**
4. **Permitir conexão**
5. **Nome:** "Sincronização Radmin VPN"

#### **No Cliente:**
- **Não precisa** configurar firewall (apenas conecta)

### 🔍 **Como Descobrir o IP do Radmin:**

1. **Abra o Radmin VPN**
2. **Clique com botão direito** no computador do servidor
3. **Copie o IP** (ex: `26.26.26.26`)
4. **Use esse IP** no `config.json` do cliente

### ✅ **Teste de Conectividade:**

#### **Do cliente, teste:**
```cmd
ping 26.26.26.26
```

**Se funcionar:** Conexão OK!  
**Se não funcionar:** Verifique a configuração do Radmin

### 🚨 **Solução de Problemas:**

#### **Problema: Não conecta no Radmin**
- ✅ Verifique se ambos estão na mesma rede
- ✅ Confirme o ID da rede e senha
- ✅ Reinicie o Radmin VPN
- ✅ Verifique o firewall

#### **Problema: Sistema não sincroniza**
- ✅ Confirme o IP do Radmin no `config.json`
- ✅ Teste o ping primeiro
- ✅ Verifique se a porta 5555 está liberada
- ✅ Confirme se a senha é a mesma

#### **Problema: Conexão instável**
- ✅ Verifique a conexão com a internet
- ✅ Reinicie o Radmin VPN
- ✅ Aumente o `reconnect_interval` no config.json

### 💡 **Dicas Importantes:**

1. **🔐 Segurança:**
   - Use senha forte no Radmin VPN
   - Use senha forte no `auth_token`
   - Mantenha o Radmin VPN atualizado

2. **⚡ Performance:**
   - Radmin VPN é gratuito até 100 usuários
   - Conexão P2P (sem servidor intermediário)
   - Baixa latência

3. **🔄 Backup:**
   - Anote o ID da rede e senha
   - Configure em ambos os computadores
   - Teste antes de usar em produção

---

## 🖥️ Instalação no Servidor (Contador)

### Passo 1: Descobrir o IP do Servidor

#### **🏠 Se usando Rede Local:**
1. Abra o Prompt de Comando (cmd)
2. Digite: `ipconfig`
3. Anote o **IPv4** (ex: 192.168.1.100)

#### **🌐 Se usando Radmin VPN:**
1. Abra o Radmin VPN
2. Clique com botão direito no seu computador
3. Copie o **IP do Radmin** (ex: 26.26.26.26)
4. **Use este IP** no config.json do cliente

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

### Passo 1: Configure o config.json

#### **🏠 Se usando Rede Local:**
```json
{
    "client": {
        "server_host": "192.168.1.100",  // IP local do servidor
        "auth_token": "SuaSenhaSegura123!"
    }
}
```

#### **🌐 Se usando Radmin VPN:**
```json
{
    "client": {
        "server_host": "26.26.26.26",    // IP do Radmin do servidor
        "auth_token": "SuaSenhaSegura123!"
    }
}
```

#### **⚠️ Importante:**
- **MESMA senha** no `auth_token` do servidor e cliente
- **IP correto** do servidor no `server_host`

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
2. **⚠️ IMPORTANTE:** Se os arquivos já existiam antes de iniciar o serviço:
   ```cmd
   python client_service.py restart
   ```
3. **Novos arquivos** criados depois do serviço iniciar sincronizam automaticamente
4. Modificações e exclusões também são sincronizadas

### No Servidor (Contador)

1. Os arquivos aparecem automaticamente em `pasta_sincronizada`
2. Organize como preferir - a estrutura de pastas é preservada

### 💡 Dica Importante

**Arquivos existentes vs Arquivos novos:**
- **Arquivos já existentes:** Precisam de restart do serviço para sincronizar
- **Arquivos novos:** Sincronizam automaticamente em tempo real
- **Modificações:** Sincronizam automaticamente

**Quando reiniciar o cliente:**
```cmd
# Sempre que tiver arquivos antigos para sincronizar
python client_service.py restart
```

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

## 🎯 Resumo: Qual Método Usar?

### 🏠 **Rede Local (Recomendado para teste):**
- ✅ **Mais simples** de configurar
- ✅ **Mais rápido** (sem internet)
- ✅ **Ideal para** teste e uso interno
- ❌ **Limitado** à mesma rede

**Use quando:** Empresa e contador estão no mesmo local/escritório

### 🌐 **Radmin VPN (Recomendado para produção):**
- ✅ **Funciona pela internet**
- ✅ **Gratuito** até 100 usuários
- ✅ **Seguro** (conexão criptografada)
- ✅ **Fácil** de configurar
- ❌ **Depende** da internet

**Use quando:** Empresa e contador estão em locais diferentes

### ☁️ **Servidor na Nuvem:**
- ✅ **Sempre disponível**
- ✅ **Profissional**
- ❌ **Custo** mensal
- ❌ **Mais complexo** de configurar

**Use quando:** Tem orçamento e quer máxima disponibilidade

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

