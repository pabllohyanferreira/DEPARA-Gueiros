# 🌍 Configuração para Uso pela Internet

## Guia Completo - Empresa e Contador em Locais Diferentes

---

## ⚠️ IMPORTANTE - Leia Primeiro!

Conectar pela internet requer configurações adicionais de rede e **atenção à segurança**.

**Recomendação:** Use VPN sempre que possível para maior segurança.

---

## 📋 CHECKLIST COMPLETO

### 🏢 **NO SERVIDOR (Contador)**

#### Passo 1: Descobrir o IP Público
- [ ] Acesse: https://www.meuip.com.br/
- [ ] Anote o IP público (ex: 200.150.100.50)
- [ ] ⚠️ Se o IP mudar frequentemente, vá para "Passo Opcional: DNS Dinâmico"

#### Passo 2: Descobrir o IP Local do Servidor
```bash
# Abra o CMD e execute:
ipconfig

# Anote o IPv4 (ex: 192.168.1.100)
```
- [ ] Anotado o IP local: _______________

#### Passo 3: Configurar Port Forwarding no Roteador

**Cada roteador é diferente, mas o processo é similar:**

1. **Acessar o Roteador:**
   - [ ] Abra navegador e acesse: `http://192.168.1.1` (ou 192.168.0.1)
   - [ ] Login com usuário/senha do roteador
   - [ ] Se não sabe, procure no manual ou na etiqueta do roteador

2. **Encontrar a opção de Port Forwarding:**
   - [ ] Procure por: "Port Forwarding", "Virtual Server", "Aplicativos e Jogos", "Encaminhamento de Porta"
   - [ ] Geralmente está em: Avançado → NAT → Port Forwarding

3. **Criar a Regra:**
   ```
   Nome/Descrição: Sincronização de Arquivos
   Porta Externa: 5555
   Porta Interna: 5555
   Protocolo: TCP
   IP do Servidor: 192.168.1.100 (seu IP local anotado)
   Status: Ativado
   ```
   - [ ] Regra criada e salva

4. **Salvar e Reiniciar:**
   - [ ] Salvar configurações
   - [ ] Reiniciar roteador se necessário

#### Passo 4: Configurar Firewall do Windows (Servidor)

```bash
# Opção 1: Via Interface Gráfica
1. Abrir "Firewall do Windows com Segurança Avançada"
2. Regras de Entrada → Nova Regra
3. Tipo: Porta
4. Protocolo: TCP
5. Porta: 5555
6. Ação: Permitir a conexão
7. Perfil: Marcar todos (Domínio, Privado, Público)
8. Nome: Servidor Sincronização
```

**OU via PowerShell (como Administrador):**
```powershell
New-NetFirewallRule -DisplayName "Servidor Sincronização" -Direction Inbound -Protocol TCP -LocalPort 5555 -Action Allow
```
- [ ] Firewall configurado

#### Passo 5: Instalar o Serviço

- [ ] Certifique-se que `config.json` tem a senha correta
- [ ] Execute como Administrador: `install_server_service.bat`
- [ ] Verifique em `services.msc` se está "Em execução"

#### Passo 6: Testar Localmente

```bash
# Execute:
python test_connection.py

# Escolha opção 1 (testar servidor)
```
- [ ] Teste local OK

---

### 💻 **NO CLIENTE (Empresa)**

#### Passo 1: Configurar o IP Público no config.json

Edite `config.json`:
```json
{
    "client": {
        "server_host": "200.150.100.50",  ← COLOQUE O IP PÚBLICO DO SERVIDOR AQUI
        "server_port": 5555,
        "auth_token": "dbaaccesskey",     ← MESMA SENHA DO SERVIDOR
        ...
    }
}
```
- [ ] IP público configurado
- [ ] Senha conferida (mesma do servidor)

#### Passo 2: Instalar o Serviço

- [ ] Execute como Administrador: `install_client_service.bat`
- [ ] Verifique em `services.msc` se está "Em execução"

#### Passo 3: Testar Conexão

```bash
# Execute:
python test_connection.py

# Escolha opção 2 (testar cliente)
```
- [ ] Teste de conexão OK
- [ ] Autenticação OK

#### Passo 4: Teste Real

- [ ] Crie um arquivo de teste em `pasta_para_sincronizar`
- [ ] Aguarde alguns segundos
- [ ] Verifique se apareceu no servidor em `pasta_sincronizada`
- [ ] Verifique os logs: `logs/client.log` e `logs/server.log`

---

## 🔄 **PASSO OPCIONAL: DNS Dinâmico (Se IP mudar)**

### Por que usar?
Se o IP público do servidor muda frequentemente, você precisará atualizar o `config.json` toda vez. DNS Dinâmico resolve isso.

### Serviços Gratuitos:
- No-IP: https://www.noip.com/
- DuckDNS: https://www.duckdns.org/
- Dynu: https://www.dynu.com/

### Como Configurar (Exemplo: No-IP)

1. **Criar Conta:**
   - [ ] Registre-se em https://www.noip.com/
   - [ ] Confirme o email

2. **Criar Hostname:**
   - [ ] Crie um hostname (ex: mecontador.ddns.net)
   - [ ] Anote o hostname

3. **Instalar Cliente No-IP:**
   - [ ] Baixe o cliente DUC (Dynamic Update Client)
   - [ ] Instale no servidor
   - [ ] Faça login e selecione o hostname
   - [ ] O cliente vai atualizar automaticamente quando o IP mudar

4. **Configurar no Cliente:**
   ```json
   {
       "client": {
           "server_host": "mecontador.ddns.net",  ← USE O HOSTNAME
           ...
       }
   }
   ```
   - [ ] Hostname configurado no config.json

---

## 🔒 **SEGURANÇA ADICIONAL (MUITO RECOMENDADO)**

### Opção 1: VPN (Mais Seguro) ⭐ RECOMENDADO

**Por que?** Cria um túnel criptografado entre empresa e contador.

**Opções:**
- **WireGuard** (mais fácil e moderno)
- **OpenVPN** (tradicional)
- **Tailscale** (muito fácil, gratuito até 20 dispositivos)
- **ZeroTier** (similar ao Tailscale)

**Vantagem:** Não precisa de port forwarding, muito mais seguro.

**Recomendo Tailscale:**
1. Instale em ambos os computadores: https://tailscale.com/
2. Faça login com Google/Microsoft
3. Ambos ficam na mesma rede virtual
4. Use o IP da Tailscale no `config.json`

### Opção 2: Senha Mais Forte

- [ ] Mude a senha em `config.json` para algo mais complexo:
   ```json
   "auth_token": "G7$kL9#mP2@vN5&qR8*wX3!"
   ```

### Opção 3: Mudar a Porta Padrão

- [ ] Em vez da porta 5555, use uma porta não padrão:
   ```json
   "port": 48273  (qualquer número entre 10000-65535)
   ```
- [ ] Ajuste no port forwarding também

### Opção 4: IP Fixo no Roteador

- [ ] Configure o DHCP do roteador para sempre dar o mesmo IP local ao servidor
- [ ] Isso evita que o port forwarding pare de funcionar

---

## ✅ **TESTE COMPLETO**

### Checklist Final:

- [ ] Servidor rodando (services.msc)
- [ ] Cliente rodando (services.msc)
- [ ] Port forwarding configurado
- [ ] Firewall liberado
- [ ] IP público ou hostname configurado no cliente
- [ ] Mesma senha em ambos
- [ ] Teste de conexão OK
- [ ] Arquivo de teste sincronizado com sucesso
- [ ] Logs sem erros críticos

### Teste de Sincronização:

1. **Criar arquivo:**
   - [ ] Crie `teste.txt` em `pasta_para_sincronizar` (cliente)

2. **Verificar:**
   - [ ] Arquivo apareceu em `pasta_sincronizada` (servidor)
   - [ ] Em menos de 5 segundos

3. **Modificar:**
   - [ ] Edite o arquivo no cliente
   - [ ] Verifique se atualizou no servidor

4. **Deletar:**
   - [ ] Delete o arquivo no cliente
   - [ ] Verifique se foi deletado no servidor

---

## 🐛 **SOLUÇÃO DE PROBLEMAS**

### Cliente não conecta:

1. **Testar conectividade:**
   ```bash
   # No cliente, teste se consegue alcançar o servidor:
   telnet IP_PUBLICO 5555
   
   # Se não funcionar, o problema é de rede/firewall
   ```

2. **Verificar Port Forwarding:**
   - Use: https://www.yougetsignal.com/tools/open-ports/
   - Digite o IP público e porta 5555
   - Deve mostrar "aberta"

3. **Verificar se servidor está escutando:**
   ```bash
   # No servidor:
   netstat -an | findstr :5555
   
   # Deve mostrar: LISTENING
   ```

4. **Verificar logs:**
   - Cliente: `logs/client.log`
   - Servidor: `logs/server.log`

### Porta aparece como fechada:

- [ ] Roteador: Port forwarding configurado corretamente?
- [ ] Servidor: Firewall liberado?
- [ ] Servidor: Serviço está rodando?
- [ ] IP local do servidor mudou?

### Conexão cai frequentemente:

- [ ] Internet instável?
- [ ] Roteador precisa reiniciar?
- [ ] Aumente `reconnect_interval` no config.json

### Arquivos não sincronizam:

- [ ] Mesma senha em ambos?
- [ ] Extensão permitida?
- [ ] Tamanho menor que 100MB?
- [ ] Verifique `logs/client.log` para erros

---

## 📊 **MONITORAMENTO**

### Verificar Status:

```bash
# Servidor:
python -c "import json; print(open('logs/server.log').readlines()[-20:])"

# Cliente:
python -c "import json; print(open('logs/client.log').readlines()[-20:])"
```

### Estatísticas:

- Arquivos sincronizados: Veja nos logs "Arquivo recebido"
- Erros: Procure por "ERROR" nos logs
- Conexões: Procure por "Cliente conectado/desconectado"

---

## 🆘 **SUPORTE RÁPIDO**

### Informações para diagnóstico:

```bash
# No Servidor:
ipconfig
python test_connection.py  (opção 1)

# No Cliente:
ping IP_PUBLICO_SERVIDOR
python test_connection.py  (opção 2)
```

---

## 🎯 **RESUMO RÁPIDO**

### Servidor (Contador):
1. Descobrir IP público
2. Port forwarding (porta 5555)
3. Firewall Windows (liberar 5555)
4. Instalar serviço

### Cliente (Empresa):
1. Colocar IP público no config.json
2. Mesma senha do servidor
3. Instalar serviço
4. Testar conexão

### Opcional mas Recomendado:
- DNS Dinâmico (se IP mudar)
- VPN (para segurança)
- Senha forte
- Porta não padrão

---

**⚠️ DICA FINAL:** Se tiver problemas, comece usando VPN (Tailscale é super fácil). Assim você evita todas as complicações de port forwarding e tem segurança garantida!

---

✅ Após seguir todos os passos, seu sistema estará funcionando pela internet de forma segura e automática!

