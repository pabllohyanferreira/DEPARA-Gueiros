# 🔄 Sistema de Sincronização de Arquivos - Serviço Windows

Sistema profissional de sincronização automática de arquivos entre empresa e contador, rodando como **Serviço do Windows** (inicia automaticamente com o sistema).

---

## ⚡ Instalação Rápida (10 minutos)

### 🚀 **PASSO A PASSO COMPLETO:**

#### **1️⃣ PRIMEIRO: Renomear o Computador**

**Para mudar de DESKTOP-IWABD para o nome do cliente:**

1. **Pressione `Win + R`**
2. **Digite:** `sysdm.cpl`
3. **Clique em:** "Alterar..." (ao lado do nome do computador)
4. **Digite o novo nome:** Ex: "CLIENTE-JOÃO" ou "EMPRESA-ABC"
5. **Clique em:** "OK"
6. **Reinicie o computador** quando solicitado

**⚠️ IMPORTANTE:** Faça isso ANTES de instalar o sistema!

#### **2️⃣ INSTALAR PYTHON**

1. **Baixe Python:** https://www.python.org/downloads/
2. **Durante a instalação:** Marque "Add Python to PATH"
3. **Verifique:** Abra cmd e digite `python --version`

#### **3️⃣ CONFIGURAR RADMIN VPN**

**No Servidor (Contador):**
1. **Baixe Radmin VPN:** https://www.radmin-vpn.com/
2. **Crie uma rede:** Nome "Contador-Empresa"
3. **Anote o ID da rede e senha**

**No Cliente (Empresa):**
1. **Instale Radmin VPN**
2. **Entre na rede:** Use o ID e senha
3. **Anote o IP do servidor** (clique direito no computador do servidor)

#### **4️⃣ CONFIGURAR O SISTEMA**

**Edite o arquivo `config.json`:**

**No Servidor:**
```json
{
    "server": {
        "auth_token": "MinhaSenh@123!Segura"
    }
}
```

**No Cliente:**
```json
{
    "client": {
        "server_host": "26.26.26.26",  // IP do Radmin do servidor
        "auth_token": "MinhaSenh@123!Segura"  // MESMA senha
    }
}
```

#### **5️⃣ INSTALAR OS SERVIÇOS**

**No Servidor:**
1. **Clique direito** em `install_server_service.bat`
2. **Execute como administrador**

**No Cliente:**
1. **Clique direito** em `install_client_service.bat`
2. **Execute como administrador**

#### **6️⃣ TESTAR**

1. **Coloque um arquivo** na pasta `pasta_para_sincronizar`
2. **Verifique se apareceu** na pasta `pasta_sincronizada` no servidor
3. **Pronto!** 🎉

---

## 📋 Características

✅ **Sincronização em tempo real** - Detecta alterações a cada 3 segundos  
✅ **Serviço do Windows** - Roda automaticamente em background  
✅ **Detecção de Radmin** - Cria pastas automaticamente para cada cliente  
✅ **Organização automática** - Arquivos organizados por cliente  
✅ **Autenticação segura** - Token de autenticação para segurança  
✅ **Sistema de logs completo** - Registra todas as operações  
✅ **Filtros inteligentes** - Ignora arquivos temporários  
✅ **Reconexão automática** - Reconecta automaticamente se a conexão cair  

---

## 🆕 Novas Funcionalidades

### 🎯 **Detecção Automática de Clientes Radmin**
- O servidor detecta automaticamente clientes Radmin conectados
- Cria pastas específicas para cada cliente automaticamente
- Monitora conexões em tempo real

### 📁 **Organização Automática por Cliente**
- Cada cliente tem sua própria pasta: `pasta_sincronizada/[Nome_Cliente]/`
- Arquivos são organizados automaticamente por cliente
- Estrutura de pastas preservada

### 📊 **Monitoramento Avançado**
- Logs detalhados com informações de cada cliente
- Contagem de arquivos por cliente
- Status das conexões Radmin em tempo real

---

## 📦 Estrutura de Arquivos

```
Gueiros/
├── config.json                      # Arquivo de configuração (simplificado)
├── file_sync_server.py             # Servidor otimizado com detecção Radmin
├── file_sync_client.py             # Cliente otimizado
├── server_service.py               # Serviço Windows do servidor
├── client_service.py               # Serviço Windows do cliente
├── requirements.txt                # Dependências Python
├── install_server_service.bat      # Instalar servidor
├── install_client_service.bat      # Instalar cliente
├── uninstall_server_service.bat    # Desinstalar servidor
├── uninstall_client_service.bat    # Desinstalar cliente
└── README.md                       # Este arquivo
```

---

## ⚙️ Configuração Simplificada

### 📋 **Estrutura do `config.json` (Otimizada):**

```json
{
    "server": {
        "host": "0.0.0.0",
        "port": 5555,
        "sync_folder": "pasta_sincronizada",
        "auth_token": "SUA_SENHA_SEGURA_AQUI",
        "log_file": "logs/server.log"
    },
    "client": {
        "server_host": "26.26.26.26",  // IP do Radmin do servidor
        "server_port": 5555,
        "watch_folder": "pasta_para_sincronizar",
        "auth_token": "SUA_SENHA_SEGURA_AQUI",  // MESMA senha do servidor
        "ignore_patterns": ["*.tmp", "~$*", "*.temp", "*.log", "Thumbs.db", ".DS_Store"],
        "log_file": "logs/client.log"
    }
}
```

### ⚠️ **Configurações Obrigatórias:**

1. **🔐 Senha de Segurança:**
   - Mude `auth_token` para uma senha forte
   - **MESMA senha** no servidor e cliente
   - Exemplo: `"MinhaSenh@123!Segura"`

2. **🌐 IP do Servidor:**
   - No cliente, configure `server_host` com o IP do Radmin do servidor
   - Descubra o IP clicando direito no computador do servidor no Radmin VPN

3. **📁 Pastas (Automáticas):**
   - `sync_folder`: Pasta principal onde arquivos são salvos
   - `watch_folder`: Pasta que o cliente monitora
   - **Subpastas por cliente são criadas automaticamente!**

---

## 🌐 Configuração do Radmin VPN

### 🚀 **Passo a Passo Rápido:**

#### **1. Download e Instalação:**
1. **Baixe:** https://www.radmin-vpn.com/
2. **Instale em ambos os computadores**

#### **2. Criar Rede (Servidor):**
1. **Abra Radmin VPN**
2. **Clique em:** "Create Network"
3. **Nome:** "Contador-Empresa"
4. **Anote:** ID da rede e senha

#### **3. Entrar na Rede (Cliente):**
1. **Abra Radmin VPN**
2. **Clique em:** "Join Network"
3. **Digite:** ID da rede e senha
4. **Anote:** IP do servidor (clique direito no computador do servidor)

#### **4. Configurar Firewall (Servidor):**
1. **Firewall do Windows** → **Regras de Entrada** → **Nova Regra**
2. **Porta** → **TCP** → **5555** → **Permitir**

### 🔍 **Descobrir IP do Servidor:**
1. **Abra Radmin VPN**
2. **Clique direito** no computador do servidor
3. **Copie o IP** (ex: `26.26.26.26`)
4. **Use no config.json** do cliente

---

## 🖥️ Instalação Final

### **Servidor (Contador):**
1. **Configure o firewall:** Porta 5555 TCP liberada
2. **Execute:** `install_server_service.bat` como administrador
3. **Pronto!** Servidor rodando automaticamente

### **Cliente (Empresa):**
1. **Configure:** `config.json` com IP do Radmin do servidor
2. **Execute:** `install_client_service.bat` como administrador
3. **Pronto!** Cliente sincronizando automaticamente

---

## 📂 Como Usar

### **Cliente (Empresa):**
1. **Coloque arquivos** na pasta `pasta_para_sincronizar`
2. **Arquivos sincronizam automaticamente** em até 3 segundos! ⚡

### **Servidor (Contador):**
1. **Arquivos aparecem automaticamente** em `pasta_sincronizada`
2. **Cada cliente tem sua própria pasta** criada automaticamente

### 📁 **Estrutura Resultante:**
```
pasta_sincronizada/
├── CLIENTE-JOÃO/          # Pasta criada automaticamente
│   ├── documento1.pdf
│   └── planilha.xlsx
├── EMPRESA-ABC/           # Pasta criada automaticamente
│   ├── contrato.docx
│   └── imagem.jpg
```

---

## 🔧 Gerenciamento

### **Verificar Status:**
1. **Pressione:** `Win + R`
2. **Digite:** `services.msc`
3. **Procure:** "Servidor/Cliente de Sincronização de Arquivos"

### **Ver Logs:**
- **Servidor:** `logs/server.log`
- **Cliente:** `logs/client.log`

---

## 🔍 Solução de Problemas

### **Cliente não conecta:**
1. Verifique se servidor está rodando
2. Confirme IP no `config.json`
3. Teste: `ping IP_DO_SERVIDOR`
4. Verifique firewall (porta 5555)

### **Arquivos não sincronizam:**
1. Verifique logs
2. Confirme senha igual nos dois computadores
3. Verifique se arquivo não está em `ignore_patterns`

---

## ⚠️ Importante

1. **Renomeie o computador ANTES** de instalar
2. **Use senha forte** no `auth_token`
3. **Configure firewall** no servidor
4. **Teste sempre** antes de usar em produção

---

**✅ Sistema otimizado com detecção automática de clientes Radmin e organização por pastas!**

