# ⚡ Guia de Instalação Rápida - Sistema de Sincronização

## 🎯 Instalação em 10 Minutos

---

## 📋 Pré-requisitos

- ✅ Python 3.7+ instalado (marque "Add Python to PATH" na instalação)
- ✅ Permissões de administrador
- ✅ Radmin VPN instalado (se for usar pela internet)

---

## 🖥️ SERVIDOR (Máquina Virtual / Contador)

### **Passo 1: Instalar Dependências**
```cmd
pip install -r requirements.txt
```

### **Passo 2: Descobrir o IP**

#### Se usar Radmin VPN:
1. Abra o Radmin VPN
2. Clique com botão direito no seu computador
3. Copie o IP (ex: `26.168.123.186`)

#### Se usar rede local:
```cmd
ipconfig
```
- Anote o IPv4 (ex: `192.168.1.100`)

### **Passo 3: Configurar o Firewall**
1. Abra: **Firewall do Windows com Segurança Avançada**
2. **Regras de Entrada** → **Nova Regra**
3. **Porta** → **TCP** → **5555**
4. **Permitir conexão**
5. Nome: **"Sincronização de Arquivos"**

### **Passo 4: Editar config.json** (Opcional)
```json
{
    "server": {
        "auth_token": "MUDE_PARA_SENHA_FORTE"
    }
}
```

### **Passo 5: Instalar o Serviço**
```cmd
# Clique com botão direito → Executar como administrador
install_server_service.bat
```

### **Passo 6: Verificar**
1. Pressione `Win + R` → digite `services.msc`
2. Procure: **"Servidor de Sincronização de Arquivos"**
3. Status: **"Em execução"** ✅

✅ **Servidor instalado com sucesso!**

---

## 💻 CLIENTE (Computador Principal / Empresa)

### **Passo 1: Instalar Dependências**
```cmd
pip install -r requirements.txt
```

### **Passo 2: Editar config.json**
```json
{
    "client": {
        "server_host": "26.168.123.186",  // IP do servidor (MUDE!)
        "auth_token": "MUDE_PARA_SENHA_FORTE"  // MESMA senha do servidor
    }
}
```

**⚠️ IMPORTANTE:**
- Use o **IP do Radmin VPN** se estiver usando VPN
- Use o **IP local** se estiver na mesma rede
- **MESMA senha** do servidor no `auth_token`

### **Passo 3: Testar Conectividade**
```cmd
ping 26.168.123.186
```
✅ Se responder: conexão OK!  
❌ Se timeout: verifique IP ou Radmin VPN

### **Passo 4: Instalar o Serviço**
```cmd
# Clique com botão direito → Executar como administrador
install_client_service.bat
```

### **Passo 5: Verificar**
1. Pressione `Win + R` → digite `services.msc`
2. Procure: **"Cliente de Sincronização de Arquivos"**
3. Status: **"Em execução"** ✅

✅ **Cliente instalado com sucesso!**

---

## 🧪 TESTE FINAL

### **No Cliente:**
1. Coloque um arquivo na pasta: `pasta_para_sincronizar` (ex: `teste.pdf`)
2. **Aguarde até 3 segundos**

### **No Servidor:**
1. Vá até a pasta: `pasta_sincronizada`
2. **Veja o arquivo aparecer automaticamente!** 🎉

⚡ **Sincronização automática a cada 3 segundos! Sem necessidade de restart!**

---

## 🔄 Como Usar Diariamente

### **Cliente (Empresa):**
- Coloque arquivos em: `pasta_para_sincronizar`
- Sincronização é **AUTOMÁTICA** a cada 3 segundos! ⚡
- **Não precisa reiniciar nada!**

### **Servidor (Contador):**
- Arquivos aparecem em: `pasta_sincronizada`
- **Automaticamente** em até 3 segundos

---

## 🚨 Solução de Problemas

### **Arquivos não sincronizam:**
1. ✅ Servidor está rodando? (`services.msc`)
2. ✅ Cliente está rodando? (`services.msc`)
3. ✅ IP está correto no `config.json`?
4. ✅ Senha é a mesma nos dois?
5. ✅ Ping funciona?
6. ✅ **Aguardou até 3 segundos?** (sincronização automática)

### **Erro de conexão:**
```cmd
# Teste conectividade
ping IP_DO_SERVIDOR

# Reinicie ambos os serviços
python server_service.py restart
python client_service.py restart
```

### **Sistema verifica constantemente:**
✅ **Loop de verificação a cada 3 segundos**
✅ **Sincronização automática em tempo real**
✅ **Não precisa reiniciar manualmente**

---

## 📂 Estrutura de Pastas

```
Cliente (Empresa):
  pasta_para_sincronizar/    ← Coloque arquivos aqui
  logs/client.log            ← Logs do cliente

Servidor (Contador):
  pasta_sincronizada/        ← Arquivos aparecem aqui
  logs/server.log            ← Logs do servidor
```

---

## 🔧 Comandos Úteis

### **Gerenciar Servidor:**
```cmd
python server_service.py start      # Iniciar
python server_service.py stop       # Parar
python server_service.py restart    # Reiniciar
python server_service.py remove     # Desinstalar
```

### **Gerenciar Cliente:**
```cmd
python client_service.py start      # Iniciar
python client_service.py stop       # Parar
python client_service.py restart    # Reiniciar
python client_service.py remove     # Desinstalar
```

### **Ver Logs:**
```cmd
type logs\server.log       # Ver log do servidor
type logs\client.log       # Ver log do cliente
```

---

## ✅ Checklist Final

### Servidor:
- [ ] Python instalado
- [ ] Dependências instaladas (`pip install -r requirements.txt`)
- [ ] IP anotado (Radmin VPN ou local)
- [ ] Firewall configurado (porta 5555)
- [ ] Senha configurada no `config.json`
- [ ] Serviço instalado e rodando

### Cliente:
- [ ] Python instalado
- [ ] Dependências instaladas
- [ ] IP do servidor no `config.json`
- [ ] Mesma senha no `config.json`
- [ ] Ping funciona para o servidor
- [ ] Serviço instalado e rodando
- [ ] Teste de sincronização OK

---

## 🎉 Pronto para Usar!

**Agora é só usar diariamente:**
1. Empresa coloca arquivos em `pasta_para_sincronizar`
2. Contador recebe em `pasta_sincronizada`
3. **Automaticamente!**

---

## 📞 Suporte Rápido

**Logs com erro?**
```cmd
type logs\client.log | findstr ERROR
type logs\server.log | findstr ERROR
```

**Testar conectividade:**
```cmd
ping IP_DO_SERVIDOR
telnet IP_DO_SERVIDOR 5555
```

**Reiniciar tudo:**
```cmd
python server_service.py restart
python client_service.py restart
```

---

**Sistema desenvolvido para sincronização segura entre empresa e contador via Radmin VPN.**

