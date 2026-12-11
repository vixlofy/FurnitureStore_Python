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

from app.models import Category


class CategoryDialog(QDialog):
    def __init__(self, category: Optional[Category] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Категория")
        self.name_edit = QLineEdit()
        self.description_edit = QTextEdit()
        self._build_ui()
        if category:
            self._load_category(category)

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setSpacing(12)
        layout.addLayout(form)

        form.addRow("Название", self.name_edit)
        form.addRow("Описание", self.description_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def _load_category(self, category: Category) -> None:
        self.name_edit.setText(category.name)
        self.description_edit.setPlainText(category.description or "")

    def payload(self) -> Dict:
        return {
            "name": self.name_edit.text().strip(),
            "description": self.description_edit.toPlainText().strip() or None,
        }
