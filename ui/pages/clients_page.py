from __future__ import annotations

from typing import List, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QBrush, QColor, QStandardItem, QStandardItemModel

from app.exceptions import DatabaseConnectionError
from app.models import Client
from app.services.client_service import ClientService
from app.ui.dialogs.client_dialog import ClientDialog


HEADERS = ["Клиент", "Контактное лицо", "Телефон", "Email", "Город", "Примечания"]


class ClientsPage(QWidget):
    def __init__(self, service: ClientService, allow_manage: bool = True) -> None:
        super().__init__()
        self.service = service
        self.allow_manage = allow_manage
        self.clients: List[Client] = []
        self.displayed: List[Client] = []

        self.model = QStandardItemModel()
        self.table = QTableView()
        self.search_edit = QLineEdit()

        self._build_ui()
        self._populate([])

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)
        self.setLayout(layout)

        header = QLabel("Клиенты")
        header.setStyleSheet("font-size: 26px; font-weight: 700;")
        layout.addWidget(header)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.search_edit.setPlaceholderText("Поиск по имени, почте или телефону…")
        self.search_edit.textChanged.connect(self._on_search)
        controls.addWidget(self.search_edit, 1)

        add_btn = QPushButton("Добавить клиента")
        add_btn.clicked.connect(self._on_add)
        add_btn.setEnabled(self.allow_manage)
        controls.addWidget(add_btn)
        self.add_btn = add_btn

        edit_btn = QPushButton("Редактировать")
        edit_btn.clicked.connect(self._on_edit)
        edit_btn.setEnabled(self.allow_manage)
        controls.addWidget(edit_btn)
        self.edit_btn = edit_btn

        delete_btn = QPushButton("Удалить")
        delete_btn.clicked.connect(self._on_delete)
        delete_btn.setEnabled(self.allow_manage)
        controls.addWidget(delete_btn)
        self.delete_btn = delete_btn
        layout.addLayout(controls)

        self.model.setHorizontalHeaderLabels(HEADERS)
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        if self.allow_manage:
            self.table.doubleClicked.connect(self._on_edit)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        if self.allow_manage:
            self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            self.table.customContextMenuRequested.connect(self._open_menu)
            self.table.selectionModel().selectionChanged.connect(self._update_actions)  # type: ignore[attr-defined]
            self._update_actions()
        layout.addWidget(self.table, 1)

    def refresh(self) -> None:
        try:
            self.clients = self.service.list_clients()
        except DatabaseConnectionError as exc:
            self._show_db_error(exc)
            return
        self._populate(self.clients)

    def _populate(self, clients: List[Client]) -> None:
        self.displayed = list(clients)
        self.model.setRowCount(0)
        for client in clients:
            row = [
                QStandardItem(client.name),
                QStandardItem(client.contact_person or "—"),
                QStandardItem(client.phone or "—"),
                QStandardItem(client.email or "—"),
                QStandardItem(client.city or "—"),
                QStandardItem(client.notes or "—"),
            ]
            for idx, item in enumerate(row):
                item.setEditable(False)
                item.setForeground(QBrush(QColor("#3c2414")))
                alignment = Qt.AlignmentFlag.AlignLeft if idx in (0, 1, 5) else Qt.AlignmentFlag.AlignCenter
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
                if idx == 5:
                    item.setForeground(QBrush(QColor("#7e6a58")))
            self.model.appendRow(row)
        self.table.resizeColumnsToContents()

    def _selected_client(self) -> Optional[Client]:
        selection = self.table.selectionModel().selectedRows()
        if not selection:
            return None
        row = selection[0].row()
        if row >= len(self.displayed):
            return None
        return self.displayed[row]

    def _update_actions(self, *_args) -> None:
        if not self.allow_manage:
            return
        has_selection = self._selected_client() is not None
        self.edit_btn.setEnabled(has_selection)
        self.delete_btn.setEnabled(has_selection)

    def _on_add(self) -> None:
        if not self.allow_manage:
            return
        dialog = ClientDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            if not payload["name"]:
                QMessageBox.warning(self, "Ошибка", "Название клиента обязательно.")
                return
            try:
                self.service.create_client(payload)
            except DatabaseConnectionError as exc:
                self._show_db_error(exc)
                return
            self.refresh()

    def _on_edit(self) -> None:
        if not self.allow_manage:
            return
        client = self._selected_client()
        if not client:
            return
        dialog = ClientDialog(client, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            try:
                self.service.update_client(client.id, payload)
            except DatabaseConnectionError as exc:
                self._show_db_error(exc)
                return
            self.refresh()

    def _on_delete(self) -> None:
        if not self.allow_manage:
            return
        client = self._selected_client()
        if not client:
            return
        confirm = QMessageBox.question(
            self,
            "Удалить клиента",
            f"Удалить клиента «{client.name}»?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                self.service.delete_client(client.id)
            except DatabaseConnectionError as exc:
                self._show_db_error(exc)
                return
            self.refresh()

    def _on_search(self, text: str) -> None:
        text = text.strip()
        if not text:
            self._populate(self.clients)
            return
        try:
            results = self.service.search(text)
        except DatabaseConnectionError as exc:
            self._show_db_error(exc)
            return
        self._populate(results)

    def _open_menu(self, pos) -> None:
        if not self.allow_manage:
            return
        client = self._selected_client()
        if not client:
            return
        menu = QMenu(self)
        edit_action = menu.addAction("Редактировать")
        delete_action = menu.addAction("Удалить")
        action = menu.exec(self.table.viewport().mapToGlobal(pos))
        if action == edit_action:
            self._on_edit()
        elif action == delete_action:
            self._on_delete()

    def _show_db_error(self, exc: DatabaseConnectionError) -> None:
        QMessageBox.critical(self, "Ошибка подключения к БД", str(exc))
