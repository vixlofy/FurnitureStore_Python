from __future__ import annotations

from typing import List, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QBrush, QColor, QStandardItem, QStandardItemModel

from app.exceptions import DatabaseConnectionError
from app.models import User
from app.services.user_service import UserService
from app.ui.dialogs.user_dialog import PasswordDialog, UserDialog


HEADERS = ["Логин", "ФИО", "Роль", "Активен", "Создан"]


class StaffPage(QWidget):
    def __init__(self, service: UserService, current_user: User) -> None:
        super().__init__()
        self.service = service
        self.current_user = current_user
        self.users: List[User] = []

        self.model = QStandardItemModel()
        self.table = QTableView()

        self._build_ui()
        self._populate([])

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)
        self.setLayout(layout)

        title = QLabel("Сотрудники")
        title.setStyleSheet("font-size: 26px; font-weight: 700;")
        layout.addWidget(title)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)

        add_btn = QPushButton("Создать сотрудника")
        add_btn.clicked.connect(self._on_add)
        buttons.addWidget(add_btn)
        self.add_btn = add_btn

        role_btn = QPushButton("Изменить роль")
        role_btn.clicked.connect(self._on_change_role)
        buttons.addWidget(role_btn)
        self.role_btn = role_btn

        password_btn = QPushButton("Сбросить пароль")
        password_btn.clicked.connect(self._on_reset_password)
        buttons.addWidget(password_btn)
        self.password_btn = password_btn

        toggle_btn = QPushButton("Активировать / блокировать")
        toggle_btn.clicked.connect(self._on_toggle_active)
        buttons.addWidget(toggle_btn)
        self.toggle_btn = toggle_btn

        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.refresh)
        buttons.addWidget(refresh_btn)

        buttons.addStretch()
        layout.addLayout(buttons)

        self.model.setHorizontalHeaderLabels(HEADERS)
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        self.table.selectionModel().selectionChanged.connect(self._update_buttons)  # type: ignore[attr-defined]
        layout.addWidget(self.table, 1)

    def refresh(self) -> None:
        try:
            self.users = self.service.list_users()
        except DatabaseConnectionError as exc:
            self._show_db_error(exc)
            return
        self._populate(self.users)

    def _populate(self, users: List[User]) -> None:
        self.model.setRowCount(0)
        for user in users:
            row = [
                QStandardItem(user.username),
                QStandardItem(user.full_name),
                QStandardItem(self._role_title(user.role)),
                QStandardItem("Да" if user.is_active else "Нет"),
                QStandardItem(user.created_at.strftime("%d.%m.%Y")),
            ]
            for idx, item in enumerate(row):
                item.setEditable(False)
                alignment = Qt.AlignmentFlag.AlignLeft if idx in (0, 1) else Qt.AlignmentFlag.AlignCenter
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
                if idx == 2:
                    item.setForeground(QBrush(QColor("#3c2414")))
                elif idx == 3:
                    item.setForeground(QBrush(QColor("#2f855a" if user.is_active else "#d8524f")))
                else:
                    item.setForeground(QBrush(QColor("#3c2414")))
            if not user.is_active:
                for item in row:
                    item.setBackground(QBrush(QColor("#fbe8e6")))
            self.model.appendRow(row)
        self.table.resizeColumnsToContents()
        self._update_buttons()

    def _selected_user(self) -> Optional[User]:
        selection = self.table.selectionModel().selectedRows()
        if not selection:
            return None
        row = selection[0].row()
        if row >= len(self.users):
            return None
        return self.users[row]

    def _on_add(self) -> None:
        dialog = UserDialog(include_password=True, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            if not payload["username"] or not payload["full_name"] or not payload["password"]:
                QMessageBox.warning(self, "Ошибка", "Заполните логин, ФИО и пароль.")
                return
            try:
                self.service.create_user(payload["username"], payload["full_name"], payload["password"], payload["role"])
            except DatabaseConnectionError as exc:
                self._show_db_error(exc)
                return
            self.refresh()

    def _on_change_role(self) -> None:
        user = self._selected_user()
        if not user:
            return
        dialog = UserDialog(
            include_password=False,
            username=user.username,
            full_name=user.full_name,
            role=user.role,
            readonly_username=True,
            parent=self,
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            if not payload["full_name"]:
                QMessageBox.warning(self, "Ошибка", "ФИО не может быть пустым.")
                return
            try:
                self.service.update_user(user.id, full_name=payload["full_name"], role=payload["role"])
            except DatabaseConnectionError as exc:
                self._show_db_error(exc)
                return
            self.refresh()

    def _on_reset_password(self) -> None:
        user = self._selected_user()
        if not user:
            return
        dialog = PasswordDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            password = dialog.password()
            if not password:
                QMessageBox.warning(self, "Ошибка", "Пароль не может быть пустым.")
                return
            try:
                self.service.reset_password(user.id, password)
            except DatabaseConnectionError as exc:
                self._show_db_error(exc)
                return
            QMessageBox.information(self, "Пароль обновлен", "Новый пароль сохранен. Сообщите его сотруднику.")

    def _on_toggle_active(self) -> None:
        user = self._selected_user()
        if not user:
            return
        if user.id == self.current_user.id:
            QMessageBox.warning(self, "Операция невозможна", "Нельзя изменить статус собственной учетной записи.")
            return
        new_status = not user.is_active
        try:
            self.service.update_user(user.id, role=user.role, is_active=new_status)
        except DatabaseConnectionError as exc:
            self._show_db_error(exc)
            return
        self.refresh()

    def _update_buttons(self, *_args) -> None:
        user = self._selected_user()
        has_selection = user is not None
        self.role_btn.setEnabled(has_selection)
        self.password_btn.setEnabled(has_selection)
        can_toggle = has_selection and user.id != self.current_user.id if user else False
        self.toggle_btn.setEnabled(can_toggle)

    def _show_db_error(self, exc: DatabaseConnectionError) -> None:
        QMessageBox.critical(self, "Ошибка подключения к БД", str(exc))

    @staticmethod
    def _role_title(role: str) -> str:
        mapping = {
            "admin": "Администратор",
            "sales_manager": "Менеджер по продажам",
        }
        return mapping.get(role, role)
