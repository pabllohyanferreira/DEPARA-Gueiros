import os
import threading
from typing import Callable, Optional

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


class ConfigWatcher(FileSystemEventHandler):
    """Observa um arquivo de configuração e dispara callback em alterações."""

    def __init__(self, config_path: str, on_change: Callable[[], None]):
        self._config_path = os.path.abspath(config_path)
        self._on_change = on_change
        self._observer: Optional[Observer] = None
        self._lock = threading.Lock()

    def start(self) -> None:
        """Inicia a observação do arquivo."""
        with self._lock:
            if self._observer is not None:
                return

            observer = Observer()
            directory = os.path.dirname(self._config_path) or "."
            observer.schedule(self, directory, recursive=False)
            observer.daemon = True
            observer.start()
            self._observer = observer

    def stop(self) -> None:
        """Interrompe a observação."""
        with self._lock:
            if self._observer is None:
                return
            self._observer.stop()
            self._observer.join(timeout=3)
            self._observer = None

    def on_modified(self, event) -> None:  # type: ignore[override]
        if event.is_directory:
            return
        if os.path.abspath(event.src_path) != self._config_path:
            return
        self._on_change()


