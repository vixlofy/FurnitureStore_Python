from __future__ import annotations

from typing import Dict, Optional

from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.models import Client


class ClientDialog(QDialog):
    def __init__(self, client: Optional[Client] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Клиент")
        self.name_edit = QLineEdit()
        self.contact_edit = QLineEdit()
        self.email_edit = QLineEdit()
        self.phone_edit = QLineEdit()
        self.city_edit = QLineEdit()
        self.address1_edit = QLineEdit()
        self.address2_edit = QLineEdit()
        self.notes_edit = QTextEdit()
        self._build_ui()
        if client:
            self._load_client(client)

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(10)
        layout.addLayout(form)

        form.addRow("Название / компания", self.name_edit)
        form.addRow("Контактное лицо", self.contact_edit)
        form.addRow("Email", self.email_edit)
        form.addRow("Телефон", self.phone_edit)
        form.addRow("Город", self.city_edit)
        form.addRow("Адрес, линия 1", self.address1_edit)
        form.addRow("Адрес, линия 2", self.address2_edit)
        form.addRow("Примечания", self.notes_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def _load_client(self, client: Client) -> None:
        self.name_edit.setText(client.name)
        self.contact_edit.setText(client.contact_person or "")
        self.email_edit.setText(client.email or "")
        self.phone_edit.setText(client.phone or "")
        self.city_edit.setText(client.city or "")
        self.address1_edit.setText(client.address_line1 or "")
        self.address2_edit.setText(client.address_line2 or "")
        self.notes_edit.setPlainText(client.notes or "")

    def payload(self) -> Dict:
        def optional(value: str) -> Optional[str]:
            value = value.strip()
            return value or None

        return {
            "name": self.name_edit.text().strip(),
            "contact_person": optional(self.contact_edit.text()),
            "email": optional(self.email_edit.text()),
            "phone": optional(self.phone_edit.text()),
            "city": optional(self.city_edit.text()),
            "address_line1": optional(self.address1_edit.text()),
            "address_line2": optional(self.address2_edit.text()),
            "notes": self.notes_edit.toPlainText().strip() or None,
        }
