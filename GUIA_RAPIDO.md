# 🚀 Guia Rápido de Instalação

## Para quem tem pressa!

### 📍 No Servidor (Computador do Contador)

1. **Descubra o IP do computador:**
   ```
   Abra o cmd e digite: ipconfig
   Anote o IPv4 (ex: 192.168.1.100)
   ```

2. **Edite o `config.json`:**
   ```json
   Na seção "server", mude:
   "auth_token": "COLOQUE_UMA_SENHA_FORTE_AQUI"
   ```

3. **Configure o Firewall:**
   - Firewall do Windows → Nova Regra
   - Porta TCP 5555
   - Permitir conexão

4. **Instale o serviço:**
   ```
   Botão direito em install_server_service.bat
   → Executar como administrador
   ```

✅ **Pronto!** Servidor instalado e rodando.

---

### 💻 No Cliente (Computador da Empresa)

1. **Edite o `config.json`:**
   ```json
   Na seção "client", mude:
   "server_host": "192.168.1.100"  ← IP do servidor
   "auth_token": "A_MESMA_SENHA_DO_SERVIDOR"
   ```

2. **Instale o serviço:**
   ```
   Botão direito em install_client_service.bat
   → Executar como administrador
   ```

3. **Teste a conexão:**
   ```
   Execute: python test_connection.py
   Escolha opção 2
   ```

✅ **Pronto!** Cliente instalado e sincronizando.

---

## 📂 Como Usar

**Na Empresa:**
- Coloque arquivos em `pasta_para_sincronizar`
- Serão enviados automaticamente para o contador

**No Contador:**
- Arquivos aparecem em `pasta_sincronizada`
- Já organizados na mesma estrutura de pastas

---

## 🔍 Verificar se está Funcionando

1. Abra `services.msc`
2. Procure:
   - "Servidor de Sincronização de Arquivos"
   - "Cliente de Sincronização de Arquivos"
3. Status deve estar: **"Em execução"**

Ou veja os logs:
- Servidor: `logs/server.log`
- Cliente: `logs/client.log`

---

## ⚠️ Problemas Comuns

**Cliente não conecta:**
- ✓ Servidor está rodando?
- ✓ IP está correto no config.json?
- ✓ Firewall liberado?
- ✓ Mesma senha nos dois?

**Arquivos não sincronizam:**
- ✓ Extensão permitida?
- ✓ Tamanho menor que 100MB?
- ✓ Não é arquivo temporário (.tmp, ~$)?

---

## 📞 Comandos Úteis

### Gerenciar Serviços
```batch
python server_service.py start/stop/restart
python client_service.py start/stop/restart
```

### Testar Conexão
```batch
python test_connection.py
```

### Ver IP
```batch
ipconfig
```

### Testar Conectividade
```batch
ping IP_DO_SERVIDOR
```

---

## 🎯 Checklist Pós-Instalação

- [ ] Serviços instalados e rodando
- [ ] Firewall configurado
- [ ] Teste de conexão OK
- [ ] Arquivo de teste sincronizado com sucesso
- [ ] Logs verificados
- [ ] Backup configurado

---

**Para instruções detalhadas, consulte o README.md**

