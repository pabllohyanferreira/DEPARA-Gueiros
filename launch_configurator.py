import os
import sys
import threading
import time

from config_api import create_uvicorn_server
from configurator_ui.main import main as launch_ui

# Configura host/porta da API que será iniciada neste wrapper.
API_HOST = os.environ.get("CONFIG_API_HOST", "127.0.0.1")
API_PORT = int(os.environ.get("CONFIG_API_PORT", "8000"))


def start_api_server() -> threading.Thread:
    server = create_uvicorn_server(host=API_HOST, port=API_PORT)

    def _run():
        try:
            server.run()
        except Exception as exc:
            print(f"[launch_configurator] Erro ao executar API: {exc}", file=sys.stderr)

    thread = threading.Thread(target=_run, name="ConfigAPIThread", daemon=True)
    thread.start()
    return thread, server


def main():
    api_thread, api_server = start_api_server()
    # Pequena espera para garantir que a API esteja pronta.
    time.sleep(0.5)
    try:
        launch_ui()
    finally:
        if api_server:
            api_server.should_exit = True
            api_server.force_exit = True
        api_thread.join(timeout=5)


if __name__ == "__main__":
    main()


