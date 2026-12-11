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

from app.models import Supplier


class SupplierDialog(QDialog):
    def __init__(self, supplier: Optional[Supplier] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Поставщик")

        self.name_edit = QLineEdit()
        self.contact_name_edit = QLineEdit()
        self.email_edit = QLineEdit()
        self.phone_edit = QLineEdit()
        self.address1_edit = QLineEdit()
        self.address2_edit = QLineEdit()
        self.city_edit = QLineEdit()
        self.region_edit = QLineEdit()
        self.postal_edit = QLineEdit()
        self.country_edit = QLineEdit()
        self.notes_edit = QTextEdit()

        self._build_ui()
        if supplier:
            self._load_supplier(supplier)

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(10)
        layout.addLayout(form)

        form.addRow("Название", self.name_edit)
        form.addRow("Контактное лицо", self.contact_name_edit)
        form.addRow("Email", self.email_edit)
        form.addRow("Телефон", self.phone_edit)
        form.addRow("Адрес, строка 1", self.address1_edit)
        form.addRow("Адрес, строка 2", self.address2_edit)
        form.addRow("Город", self.city_edit)
        form.addRow("Регион", self.region_edit)
        form.addRow("Индекс", self.postal_edit)
        form.addRow("Страна", self.country_edit)
        form.addRow("Примечания", self.notes_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def _load_supplier(self, supplier: Supplier) -> None:
        self.name_edit.setText(supplier.name)
        self.contact_name_edit.setText(supplier.contact_name or "")
        self.email_edit.setText(supplier.contact_email or "")
        self.phone_edit.setText(supplier.contact_phone or "")
        self.address1_edit.setText(supplier.address_line1 or "")
        self.address2_edit.setText(supplier.address_line2 or "")
        self.city_edit.setText(supplier.city or "")
        self.region_edit.setText(supplier.region or "")
        self.postal_edit.setText(supplier.postal_code or "")
        self.country_edit.setText(supplier.country or "")
        self.notes_edit.setPlainText(supplier.notes or "")

    def payload(self) -> Dict:
        def optional(value: str) -> Optional[str]:
            value = value.strip()
            return value or None

        return {
            "name": self.name_edit.text().strip(),
            "contact_name": optional(self.contact_name_edit.text()),
            "contact_email": optional(self.email_edit.text()),
            "contact_phone": optional(self.phone_edit.text()),
            "address_line1": optional(self.address1_edit.text()),
            "address_line2": optional(self.address2_edit.text()),
            "city": optional(self.city_edit.text()),
            "region": optional(self.region_edit.text()),
            "postal_code": optional(self.postal_edit.text()),
            "country": optional(self.country_edit.text()),
            "notes": self.notes_edit.toPlainText().strip() or None,
        }
