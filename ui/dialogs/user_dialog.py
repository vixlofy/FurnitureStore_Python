from __future__ import annotations

from typing import Dict, Optional

from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

ROLE_OPTIONS = [
    ("Администратор", "admin"),
    ("Менеджер по продажам", "sales_manager"),
]


class UserDialog(QDialog):
    def __init__(
        self,
        include_password: bool = True,
        username: Optional[str] = None,
        full_name: Optional[str] = None,
        role: str = "sales_manager",
        readonly_username: bool = False,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Сотрудник")
        self.username_edit = QLineEdit()
        self.full_name_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.role_box = QComboBox()
        for label, value in ROLE_OPTIONS:
            self.role_box.addItem(label, value)

        if username:
            self.username_edit.setText(username)
        self.username_edit.setReadOnly(readonly_username)
        if full_name:
            self.full_name_edit.setText(full_name)
        index = self.role_box.findData(role)
        if index >= 0:
            self.role_box.setCurrentIndex(index)

        self.include_password = include_password
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(10)
        form.addRow("Логин", self.username_edit)
        form.addRow("ФИО", self.full_name_edit)
        if self.include_password:
            form.addRow("Пароль", self.password_edit)
        form.addRow("Роль", self.role_box)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def payload(self) -> Dict:
        return {
            "username": self.username_edit.text().strip(),
            "full_name": self.full_name_edit.text().strip(),
            "role": self.role_box.currentData(),
            "password": self.password_edit.text() if self.include_password else None,
        }


class PasswordDialog(QDialog):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Сброс пароля")
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(10)
        form.addRow("Новый пароль", self.password_edit)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def password(self) -> str:
        return self.password_edit.text()
