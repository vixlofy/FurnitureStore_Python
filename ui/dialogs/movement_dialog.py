from __future__ import annotations

from typing import Optional

from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.services.inventory_service import MovementPayload


class MovementDialog(QDialog):
    def __init__(self, product_id: int, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Движение запасов")
        self.product_id = product_id

        self.type_box = QComboBox()
        self.quantity_spin = QDoubleSpinBox()
        self.reference_edit = QLineEdit()
        self.performed_by_edit = QLineEdit()
        self.note_edit = QTextEdit()

        self._configure_fields()
        self._build_ui()

    def _configure_fields(self) -> None:
        self.type_box.addItems(["stock_in", "stock_out", "adjustment"])
        self.quantity_spin.setRange(-100000, 100000)
        self.quantity_spin.setDecimals(0)
        self.quantity_spin.setValue(1)
        self.performed_by_edit.setText("Склад №1")

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(12)
        layout.addLayout(form)

        form.addRow("Тип движения", self.type_box)
        form.addRow("Количество", self.quantity_spin)
        form.addRow("Основание / документ", self.reference_edit)
        form.addRow("Исполнитель", self.performed_by_edit)
        form.addRow("Комментарий", self.note_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def payload(self) -> MovementPayload:
        quantity = int(self.quantity_spin.value())
        if self.type_box.currentText() == "stock_out" and quantity > 0:
            quantity *= -1
        return MovementPayload(
            product_id=self.product_id,
            movement_type=self.type_box.currentText(),
            quantity_change=quantity,
            reference=self.reference_edit.text().strip() or "",
            note=self.note_edit.toPlainText().strip(),
            performed_by=self.performed_by_edit.text().strip() or "Не указан",
        )
