from __future__ import annotations

from decimal import Decimal
from typing import Dict, Optional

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

from app.models import Category, Product, Supplier


class ProductDialog(QDialog):
    def __init__(self, categories: list[Category], suppliers: list[Supplier], product: Optional[Product] = None, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Новый товар" if product is None else "Редактирование товара")
        self.setMinimumWidth(500)
        self.categories = categories
        self.suppliers = suppliers
        self.product = product

        self.sku_edit = QLineEdit()
        self.name_edit = QLineEdit()
        self.category_box = QComboBox()
        self.supplier_box = QComboBox()
        self.cost_price_spin = QDoubleSpinBox()
        self.retail_price_spin = QDoubleSpinBox()
        self.stock_spin = QDoubleSpinBox()
        self.min_stock_spin = QDoubleSpinBox()
        self.status_box = QComboBox()
        self.color_edit = QLineEdit()
        self.material_edit = QLineEdit()
        self.dimensions_edit = QLineEdit()
        self.description_edit = QTextEdit()

        self._configure_fields()
        self._build_ui()
        if product:
            self._load_product(product)

    def _configure_fields(self) -> None:
        for box in (self.category_box, self.supplier_box):
            box.setEditable(False)
        self.category_box.addItem("— Не выбрано —", None)
        for category in self.categories:
            self.category_box.addItem(category.name, category.id)

        self.supplier_box.addItem("— Не выбрано —", None)
        for supplier in self.suppliers:
            self.supplier_box.addItem(supplier.name, supplier.id)

        for spin in (self.cost_price_spin, self.retail_price_spin):
            spin.setRange(0, 10_000_000)
            spin.setDecimals(2)
            spin.setSingleStep(500)

        for spin in (self.stock_spin, self.min_stock_spin):
            spin.setRange(0, 100_000)
            spin.setDecimals(0)

        self.status_box.addItems(["active", "archived", "draft"])

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(12)
        layout.addLayout(form)

        form.addRow("Артикул (SKU)", self.sku_edit)
        form.addRow("Название", self.name_edit)
        form.addRow("Категория", self.category_box)
        form.addRow("Поставщик", self.supplier_box)
        form.addRow("Закупочная цена", self.cost_price_spin)
        form.addRow("Розничная цена", self.retail_price_spin)
        form.addRow("Текущее количество", self.stock_spin)
        form.addRow("Минимальный запас", self.min_stock_spin)
        form.addRow("Статус", self.status_box)
        form.addRow("Цвет", self.color_edit)
        form.addRow("Материал", self.material_edit)
        form.addRow("Габариты", self.dimensions_edit)
        form.addRow("Описание", self.description_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def _load_product(self, product: Product) -> None:
        self.sku_edit.setText(product.sku)
        self.name_edit.setText(product.name)
        index = self.category_box.findData(product.category_id)
        if index >= 0:
            self.category_box.setCurrentIndex(index)
        index = self.supplier_box.findData(product.supplier_id)
        if index >= 0:
            self.supplier_box.setCurrentIndex(index)
        self.cost_price_spin.setValue(float(product.cost_price))
        self.retail_price_spin.setValue(float(product.retail_price))
        self.stock_spin.setValue(product.stock_quantity)
        self.min_stock_spin.setValue(product.min_stock_level)
        status_index = self.status_box.findText(product.status)
        if status_index >= 0:
            self.status_box.setCurrentIndex(status_index)
        self.color_edit.setText(product.color or "")
        self.material_edit.setText(product.material or "")
        self.dimensions_edit.setText(product.dimensions or "")
        self.description_edit.setPlainText(product.description or "")

    def payload(self) -> Dict:
        category_id = self.category_box.currentData()
        supplier_id = self.supplier_box.currentData()
        return {
            "sku": self.sku_edit.text().strip(),
            "name": self.name_edit.text().strip(),
            "category_id": category_id,
            "supplier_id": supplier_id,
            "cost_price": Decimal(str(self.cost_price_spin.value())),
            "retail_price": Decimal(str(self.retail_price_spin.value())),
            "stock_quantity": int(self.stock_spin.value()),
            "min_stock_level": int(self.min_stock_spin.value()),
            "status": self.status_box.currentText(),
            "color": self.color_edit.text().strip() or None,
            "material": self.material_edit.text().strip() or None,
            "dimensions": self.dimensions_edit.text().strip() or None,
            "description": self.description_edit.toPlainText().strip() or None,
        }
