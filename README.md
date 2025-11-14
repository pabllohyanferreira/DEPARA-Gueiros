# 🔄 Sistema de Sincronização de Arquivos – Guia Completo

Este repositório concentra todo o ecossistema do **Projeto Gueiros**:

- **Serviços Windows** de cliente e servidor para sincronização automática de arquivos.
- **API FastAPI** para leitura/atualização programática do `config.json`.
- **Aplicativo desktop PySide6** (Configurador) para ajustes visuais de IP, porta, token e pastas.
- **Scripts utilitários** para instalação, remoção e empacotamento do sistema.

Se você já conhece o processo e quer um passo a passo resumido, veja também `INSTALACAO_RAPIDA.md`.  
Este README foi pensado para quem precisa implantar, operar e manter todo o sistema.

---

## 📁 Estrutura do Repositório

```
Gueiros/
├── config.json                     # Configurações compartilhadas por servidor/cliente
├── config_api.py                   # API FastAPI para edição do config.json
├── config_watcher.py               # Observador que detecta alterações do config.json
├── configurator_ui/                # Aplicativo desktop (PySide6)
│   ├── __init__.py
│   ├── api_client.py
│   └── main.py
├── launch_configurator.py          # Launcher que sobe a API e abre a interface
├── build_configurator.spec         # Arquivo do PyInstaller para gerar o executável
├── file_sync_server.py             # Servidor de sincronização (com reload automático)
├── file_sync_client.py             # Cliente de sincronização
├── server_service.py               # Serviço Windows do servidor (inicia servidor + API)
├── client_service.py               # Serviço Windows do cliente
├── install_*.bat / uninstall_*.bat # Scripts para instalar/remover serviços
├── requirements.txt                # Dependências Python
├── logs/                           # Logs padrão (servidor/cliente)
└── pasta_para_sincronizar/         # Pasta exemplo monitorada pelo cliente
```

---

## ✅ Pré-requisitos e Preparação

1. **Renomear o computador** (opcional, mas recomendado)  
   - `Win + R` → `sysdm.cpl` → guia “Nome do Computador” → “Alterar...” → defina algo como `CLIENTE-EMPRESA`.  
   - Reinicie após aplicar.

2. **Instalar Python 3.12 (64 bits)**  
   - Baixe em https://www.python.org/downloads/release/python-3125/  
   - Marque **“Add Python to PATH”** durante a instalação.  
   - Verifique com `python --version` ou `py -3.12 --version`.

3. **(Opcional) Radmin VPN**  
   - Instale e configure uma rede privada: https://www.radmin-vpn.com/  
   - Guarde o IP do servidor para preencher no `config.json`.

4. **Liberar firewall**  
   - Crie uma regra de entrada TCP para a porta configurada (padrão 5555) no servidor.

---

## ⚙️ Configurando o `config.json`

| Caminho                 | Descrição                                                                                     |
|-------------------------|-------------------------------------------------------------------------------------------------|
| `server.host`           | IP/host que o servidor escuta (`0.0.0.0` para todas as interfaces).                           |
| `server.port`           | Porta TCP do servidor.                                                                          |
| `server.sync_folder`    | Pasta onde os arquivos recebidos serão gravados.                                                |
| `server.auth_token`     | Token secreto compartilhado com todos os clientes.                                              |
| `server.log_file`       | Caminho do log do servidor.                                                                     |
| `client.server_host`    | IP/host do servidor (use o IP da rede Radmin quando aplicável).                                 |
| `client.server_port`    | Porta do servidor.                                                                              |
| `client.watch_folder`   | Pasta monitorada pelo cliente (arquivos novos/modificados são enviados).                        |
| `client.auth_token`     | Token usado para autenticação no servidor (deve ser igual ao do servidor).                      |
| `client.ignore_patterns`| Lista de padrões ignorados (um por linha no configurador).                                      |
| `client.log_file`       | Caminho do log do cliente.                                                                      |

**Regras de ouro**

- **Nunca** deixe `auth_token` vazio. Use uma senha forte e igual nos dois lados.
- Ajuste os caminhos para pastas válidas antes de iniciar os serviços.
- Sempre que o arquivo for alterado, cliente e servidor recarregarão as configurações automaticamente.

---

## 🖥️ Instalando como Serviço do Windows

### Servidor
1. Configure `config.json`.
2. Abra PowerShell como administrador.
3. Execute:
   ```powershell
   .\install_server_service.bat
   ```
4. O serviço `FileSyncServer` aparecerá em `services.msc` e iniciará automaticamente.  
   - Ele executa `file_sync_server.py` **e** a API (`config_api.py`) em `http://127.0.0.1:8000`.  
   - Logs ficam em `logs/server.log`.

### Cliente
1. Ajuste `config.json` com IP/porta/token do servidor.
2. Execute:
   ```powershell
   .\install_client_service.bat
   ```
3. O serviço `FileSyncClient` passa a monitorar `watch_folder`.  
   - Logs em `logs/client.log`.

Para remover, utilize os scripts `uninstall_server_service.bat` e `uninstall_client_service.bat`.

---

## 🌐 API de Configuração (FastAPI)

Disponível por padrão em `http://127.0.0.1:8000` (subida junto ao serviço do servidor).

Endpoints principais:
- `GET /health` → status da API.
- `GET /config` → retorna o `config.json`.
- `PUT /config` → sobrescreve o `config.json` (gera backup automático em `config_backups/`).

> Para uso manual ou testes sem o serviço, execute:
```powershell
python config_api.py
```

---

## 🖱️ Aplicativo Configurador Desktop

### Executar a partir do código
```powershell
python -m pip install -r requirements.txt
python launch_configurator.py
```
- O launcher inicia a API (caso não esteja rodando) e abre a interface PySide6.
- **Aba Servidor**: host, porta, pasta de sincronização, token e log.
- **Aba Cliente**: host/porta, pasta monitorada, token, padrões ignorados e log.
- **Botões principais**:
  - `Recarregar` → lê o `config.json` atual.
  - `Testar API` → executa `GET /health`.
  - `Salvar alterações` → envia `PUT /config` e o watcher aplica a nova configuração.

### Gerar executável (PyInstaller)
> Necessário Python **3.12** — o PySide6 ainda não disponibiliza builds para 3.14.

```powershell
py -3.12 -m venv venv-build
venv-build\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
pyinstaller build_configurator.spec
```

- O executável aparece em `dist\GueirosConfigurator.exe`.
- Ele já inicia a API internamente (`launch_configurator.py`) e, em seguida, a UI.
- Após gerar uma nova versão, opcionalmente limpe `build/` e `dist/` caso não precise guardar os artefatos.

---

## 🔄 Fluxo Operacional Recomendado

1. **Implantação inicial**
   - Definir IP/token/pastas no `config.json`.
   - Instalar serviços do servidor e cliente.
2. **Uso diário**
   - Cliente monitora a pasta configurada a cada 3 segundos.
   - Servidor organiza por cliente/mês e registra logs.
3. **Ajustes de configuração**
   - Abrir o configurador (via launcher ou `.exe`).
   - Atualizar dados e salvar. O watcher reinicia automaticamente.
4. **Monitoramento**
   - Verificar `logs/server.log` e `logs/client.log`.
   - Conferir backups em `config_backups/` se precisar restaurar versões anteriores.

---

## 🧹 Limpeza e Boas Práticas

- **Não versione ambientes virtuais** (`venv/`, `venv-build/`) ou pastas temporárias de build.  
  (O repositório já está limpo: `build/` e `venv-build/` foram removidos.)
- **Separar artefatos distribuíveis**: mantenha `dist/` apenas com o executável final.
- **Rotina de backups**: limpe periodicamente `config_backups/` e pastas de log, mantendo apenas o que for útil para auditoria.

---

## 🆘 Solução de Problemas

| Problema                                | Ação sugerida                                                                 |
|----------------------------------------|-------------------------------------------------------------------------------|
| Cliente não conecta                     | Confirme se o serviço do servidor está ativo, valide IP/porta/token, teste `ping`. |
| Arquivos não sincronizam                | Confira `logs/client.log`, permissões da pasta monitorada e `ignore_patterns`. |
| Configurador não abre                   | Execute `launch_configurator.py` em um prompt com dependências instaladas; verifique se a API responde em `127.0.0.1:8000`. |
| Erro ao gerar `.exe`                    | Garanta que está usando Python 3.12 e repita os comandos do PyInstaller.      |
| Logs vazios ou ausência de diretórios   | Verifique caminhos informados no `config.json` e permissões de escrita.       |

---

