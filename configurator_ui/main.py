from __future__ import annotations

import sys
from typing import Dict, List

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QStatusBar,
    QTabWidget,
    QVBoxLayout,
    QWidget,
    QPlainTextEdit,
)

from configurator_ui.api_client import ConfigServiceClient


class ConfiguratorWindow(QMainWindow):
    def __init__(self, client: ConfigServiceClient | None = None) -> None:
        super().__init__()
        self.setWindowTitle("Gueiros Configurador")
        self.resize(640, 520)
        self.setWindowIcon(QIcon())  # Placeholder; pode ser substituído por ícone personalizado

        self.client = client or ConfigServiceClient()

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.server_host_input = QLineEdit()
        self.server_port_input = QSpinBox()
        self.server_port_input.setRange(1, 65535)
        self.server_sync_folder_input = QLineEdit()
        self.server_auth_token_input = QLineEdit()
        self.server_auth_token_input.setEchoMode(QLineEdit.PasswordEchoOnEdit)
        self.server_log_file_input = QLineEdit()

        self.client_server_host_input = QLineEdit()
        self.client_server_port_input = QSpinBox()
        self.client_server_port_input.setRange(1, 65535)
        self.client_watch_folder_input = QLineEdit()
        self.client_auth_token_input = QLineEdit()
        self.client_auth_token_input.setEchoMode(QLineEdit.PasswordEchoOnEdit)
        self.client_ignore_patterns_input = QPlainTextEdit()
        self.client_log_file_input = QLineEdit()

        self._build_layout()
        self._connect_signals()

        self.load_config()

    def _build_layout(self) -> None:
        tabs = QTabWidget()
        tabs.addTab(self._build_server_tab(), "Servidor")
        tabs.addTab(self._build_client_tab(), "Cliente")

        actions_layout = QHBoxLayout()
        actions_layout.addStretch()

        self.refresh_button = QPushButton("Recarregar")
        self.test_button = QPushButton("Testar API")
        self.save_button = QPushButton("Salvar alterações")

        actions_layout.addWidget(self.refresh_button)
        actions_layout.addWidget(self.test_button)
        actions_layout.addWidget(self.save_button)

        container = QWidget()
        main_layout = QVBoxLayout(container)
        main_layout.addWidget(tabs)
        main_layout.addLayout(actions_layout)

        self.setCentralWidget(container)

    def _build_server_tab(self) -> QWidget:
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.addRow("Host/IP:", self.server_host_input)
        layout.addRow("Porta:", self.server_port_input)
        layout.addRow("Pasta de sincronização:", self.server_sync_folder_input)
        layout.addRow("Token de autenticação:", self.server_auth_token_input)
        layout.addRow("Arquivo de log:", self.server_log_file_input)
        return tab

    def _build_client_tab(self) -> QWidget:
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.addRow("Host do servidor:", self.client_server_host_input)
        layout.addRow("Porta do servidor:", self.client_server_port_input)
        layout.addRow("Pasta monitorada:", self.client_watch_folder_input)
        layout.addRow("Token de autenticação:", self.client_auth_token_input)
        layout.addRow("Padrões ignorados (1 por linha):", self.client_ignore_patterns_input)
        layout.addRow("Arquivo de log:", self.client_log_file_input)
        return tab

    def _connect_signals(self) -> None:
        self.refresh_button.clicked.connect(self.load_config)
        self.save_button.clicked.connect(self.handle_save)
        self.test_button.clicked.connect(self.handle_test)

    def load_config(self) -> None:
        self.status_bar.showMessage("Carregando configuração...", 5000)
        try:
            config = self.client.fetch_config()
        except RuntimeError as exc:
            self._show_error("Não foi possível carregar a configuração", str(exc))
            self.status_bar.clearMessage()
            return

        server = config.get("server", {})
        client_cfg = config.get("client", {})

        self.server_host_input.setText(server.get("host", ""))
        self.server_port_input.setValue(server.get("port", 0) or 0)
        self.server_sync_folder_input.setText(server.get("sync_folder", ""))
        self.server_auth_token_input.setText(server.get("auth_token", ""))
        self.server_log_file_input.setText(server.get("log_file", ""))

        self.client_server_host_input.setText(client_cfg.get("server_host", ""))
        self.client_server_port_input.setValue(client_cfg.get("server_port", 0) or 0)
        self.client_watch_folder_input.setText(client_cfg.get("watch_folder", ""))
        self.client_auth_token_input.setText(client_cfg.get("auth_token", ""))
        ignore_patterns = client_cfg.get("ignore_patterns", []) or []
        self.client_ignore_patterns_input.setPlainText("\n".join(ignore_patterns))
        self.client_log_file_input.setText(client_cfg.get("log_file", ""))

        self.status_bar.showMessage("Configuração carregada.", 3000)

    def handle_save(self) -> None:
        payload = self._collect_payload()
        self.status_bar.showMessage("Salvando configuração...", 5000)
        try:
            response = self.client.update_config(payload)
        except RuntimeError as exc:
            self._show_error("Não foi possível salvar a configuração", str(exc))
            self.status_bar.clearMessage()
            return

        message = response.get("message", "Configuração atualizada.")
        self._show_info("Configuração salva", message)
        self.status_bar.showMessage(message, 5000)

    def handle_test(self) -> None:
        self.status_bar.showMessage("Testando comunicação com a API...", 5000)
        try:
            data = self.client.healthcheck()
        except RuntimeError as exc:
            self._show_error("Falha no teste de saúde", str(exc))
            self.status_bar.clearMessage()
            return

        status = data.get("status", "desconhecido")
        self._show_info("API respondendo", f"Status: {status}")
        self.status_bar.showMessage("API respondendo corretamente.", 4000)

    def _collect_payload(self) -> Dict[str, Dict]:
        ignore_patterns_text = self.client_ignore_patterns_input.toPlainText()
        ignore_patterns: List[str] = [
            line.strip() for line in ignore_patterns_text.splitlines() if line.strip()
        ]

        payload = {
            "server": {
                "host": self.server_host_input.text().strip(),
                "port": int(self.server_port_input.value()),
                "sync_folder": self.server_sync_folder_input.text().strip(),
                "auth_token": self.server_auth_token_input.text().strip(),
                "log_file": self.server_log_file_input.text().strip(),
            },
            "client": {
                "server_host": self.client_server_host_input.text().strip(),
                "server_port": int(self.client_server_port_input.value()),
                "watch_folder": self.client_watch_folder_input.text().strip(),
                "auth_token": self.client_auth_token_input.text().strip(),
                "ignore_patterns": ignore_patterns,
                "log_file": self.client_log_file_input.text().strip(),
            },
        }
        return payload

    def _show_info(self, title: str, message: str) -> None:
        QMessageBox.information(self, title, message, QMessageBox.Ok)

    def _show_error(self, title: str, message: str) -> None:
        QMessageBox.critical(self, title, message, QMessageBox.Ok)


def main() -> None:
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    window = ConfiguratorWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()


