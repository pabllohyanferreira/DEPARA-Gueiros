import json
import logging
import shutil
import sys
import time
from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator


if getattr(sys, "frozen", False):
    # Para executáveis, sempre usar o config.json da raiz do projeto
    # O executável geralmente está em dist/, então a raiz é o diretório pai
    EXE_DIR = Path(sys.executable).resolve().parent
    
    # Estratégia: procurar o config.json na raiz do projeto
    # Assumimos que o executável está em uma subpasta (ex: dist/)
    # e o config.json está na raiz do projeto (diretório pai)
    PROJECT_ROOT = EXE_DIR.parent
    CONFIG_PATH = PROJECT_ROOT / "config.json"
    
    # Se não encontrou na raiz, procura subindo os diretórios
    if not CONFIG_PATH.exists():
        current_dir = EXE_DIR
        while current_dir != current_dir.parent:  # Para quando chegar na raiz do sistema
            potential_config = current_dir / "config.json"
            if potential_config.exists():
                CONFIG_PATH = potential_config
                PROJECT_ROOT = current_dir
                break
            current_dir = current_dir.parent
    
    # Se ainda não encontrou, tenta copiar do diretório temporário (onefile)
    if not CONFIG_PATH.exists() and hasattr(sys, "_MEIPASS"):
        temp_config = Path(sys._MEIPASS) / "config.json"
        if temp_config.exists():
            PROJECT_ROOT.mkdir(parents=True, exist_ok=True)
            shutil.copy2(temp_config, CONFIG_PATH)
    
    BASE_DIR = PROJECT_ROOT
    BACKUP_DIR = BASE_DIR / "config_backups"
else:
    # Modo desenvolvimento: usa o diretório do arquivo atual
    BASE_DIR = Path(__file__).resolve().parent
    CONFIG_PATH = BASE_DIR / "config.json"
    BACKUP_DIR = BASE_DIR / "config_backups"

logger = logging.getLogger("config_api")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def _ensure_config_exists() -> None:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Arquivo de configuração não encontrado em {CONFIG_PATH}")


def _load_config_dict() -> dict:
    _ensure_config_exists()
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def _write_config_dict(data: dict) -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    backup_file = BACKUP_DIR / f"config_{timestamp}.json"
    try:
        shutil.copy(CONFIG_PATH, backup_file)
        logger.info("Backup criado: %s", backup_file.name)
    except Exception as exc:
        logger.warning("Falha ao criar backup: %s", exc)

    with CONFIG_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        f.write("\n")


class ServerConfig(BaseModel):
    host: str = Field(..., description="Host/IP onde o servidor escuta conexões do cliente.")
    port: int = Field(..., ge=1, le=65535, description="Porta TCP do servidor.")
    sync_folder: str = Field(..., description="Pasta onde os arquivos recebidos são salvos.")
    auth_token: str = Field(..., min_length=1, description="Token de autenticação compartilhado.")
    log_file: str = Field(..., description="Arquivo de log do servidor.")

    @validator("host")
    def validate_host(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Host não pode ser vazio.")
        return value


class ClientConfig(BaseModel):
    server_host: str = Field(..., description="Endereço do servidor que irá receber os arquivos.")
    server_port: int = Field(..., ge=1, le=65535, description="Porta do servidor para conexão.")
    watch_folder: str = Field(..., description="Pasta que será monitorada para envio de arquivos.")
    auth_token: str = Field(..., min_length=1, description="Token usado para autenticação com o servidor.")
    ignore_patterns: List[str] = Field(default_factory=list, description="Padrões de arquivos que serão ignorados.")
    log_file: str = Field(..., description="Arquivo de log do cliente.")

    @validator("server_host", "watch_folder", "log_file")
    def validate_not_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Valor não pode ser vazio.")
        return value


class AppConfig(BaseModel):
    server: ServerConfig
    client: ClientConfig


class UpdateSummary(BaseModel):
    message: str


app = FastAPI(
    title="Gueiros Config API",
    version="2.0.0",
    description="API REST para leitura e atualização do config.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", summary="Verifica se a API está no ar")
def healthcheck() -> dict:
    return {"status": "ok"}


@app.get(
    "/config",
    response_model=AppConfig,
    summary="Obtém a configuração atual",
)
def get_config() -> AppConfig:
    try:
        data = _load_config_dict()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=500, detail=f"Falha ao interpretar config.json: {exc}")

    return AppConfig(**data)


@app.put(
    "/config",
    response_model=UpdateSummary,
    summary="Atualiza a configuração",
)
def update_config(payload: AppConfig) -> UpdateSummary:
    try:
        _write_config_dict(payload.dict())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Falha ao salvar config.json: {exc}")

    return UpdateSummary(message="Configuração atualizada com sucesso.")


def create_uvicorn_server(host: str = "127.0.0.1", port: int = 8000):
    import uvicorn

    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        log_level="info",
        reload=False,
        log_config=None,
        access_log=False,
    )
    return uvicorn.Server(config)


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = create_uvicorn_server(host=host, port=port)
    server.run()


if __name__ == "__main__":
    run()


