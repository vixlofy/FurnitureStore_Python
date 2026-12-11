from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QBrush, QColor, QStandardItem, QStandardItemModel

from app.models import InventoryMovement, Product
from app.services.inventory_service import InventoryService
from app.ui.dialogs.movement_dialog import MovementDialog


class InventoryPage(QWidget):
    def __init__(self, service: InventoryService, allow_record: bool = True) -> None:
        super().__init__()
        self.service = service
        self.allow_record = allow_record
        self.products: list[Product] = []
        self.model = QStandardItemModel()
        self.table = QTableView()
        self.product_selector = QComboBox()

        self._build_ui()
        self.model.setRowCount(0)

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        self.setLayout(layout)

        header = QLabel("Движение товаров")
        header.setStyleSheet("font-size: 26px; font-weight: 700;")
        layout.addWidget(header)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        layout.addLayout(controls)

        self.product_selector.setPlaceholderText("Выберите товар для операции")
        controls.addWidget(self.product_selector, 1)

        add_btn = QPushButton("Новая операция")
        add_btn.clicked.connect(self._record_movement)
        add_btn.setEnabled(self.allow_record)
        controls.addWidget(add_btn)
        self.add_btn = add_btn

        refresh_btn = QPushButton("Обновить")
        refresh_btn.clicked.connect(self.refresh)
        controls.addWidget(refresh_btn)

        headers = ["Дата", "Товар", "Тип", "Изменение", "Основание", "Комментарий", "Исполнитель"]
        self.model.setHorizontalHeaderLabels(headers)
        self.table.setModel(self.model)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table, 1)

    def refresh(self) -> None:
        self._reload_products()
        movements = self.service.recent_movements(50)
        self._populate_movements(movements)

    def _reload_products(self) -> None:
        self.products = self.service.list_products()
        current = self.product_selector.currentData()
        self.product_selector.blockSignals(True)
        self.product_selector.clear()
        for product in self.products:
            label = f"{product.sku} · {product.name}"
            self.product_selector.addItem(label, product.id)
        if current is not None:
            index = self.product_selector.findData(current)
            if index >= 0:
                self.product_selector.setCurrentIndex(index)
        self.product_selector.blockSignals(False)

    def _populate_movements(self, movements: list[InventoryMovement]) -> None:
        self.model.setRowCount(0)
        for movement in movements:
            product = movement.product
            row = [
                QStandardItem(movement.created_at.strftime("%d.%m.%Y %H:%M")),
                QStandardItem(f"{product.sku} · {product.name}" if product else "—"),
                QStandardItem(self._translate_type(movement.movement_type)),
                QStandardItem(str(movement.quantity_change)),
                QStandardItem(movement.reference or "—"),
                QStandardItem(movement.note or "—"),
                QStandardItem(movement.performed_by or "—"),
            ]
            for index, item in enumerate(row):
                item.setEditable(False)
                item.setForeground(QBrush(QColor("#3c2414")))
                alignment = Qt.AlignmentFlag.AlignLeft if index in (0, 1, 4, 5, 6) else Qt.AlignmentFlag.AlignCenter
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
                if index == 2:
                    item.setForeground(self._movement_color(movement.movement_type))
                if index == 3:
                    item.setForeground(self._quantity_color(movement.quantity_change))
                    item.setBackground(QBrush(self._quantity_background(movement.quantity_change)))
            self.model.appendRow(row)
        self.table.resizeColumnsToContents()

    def _selected_product_id(self) -> Optional[int]:
        return self.product_selector.currentData()

    def _record_movement(self) -> None:
        if not self.allow_record:
            return
        product_id = self._selected_product_id()
        if product_id is None:
            QMessageBox.warning(self, "Товар не выбран", "Выберите товар для движения.")
            return
        dialog = MovementDialog(product_id, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            if payload.quantity_change == 0:
                QMessageBox.warning(self, "Пустая операция", "Количество не может быть нулевым.")
                return
            self.service.record_movement(payload)
            self.refresh()

    @staticmethod
    def _translate_type(movement_type: str) -> str:
        mapping = {
            "stock_in": "Поступление",
            "stock_out": "Отгрузка",
            "adjustment": "Корректировка",
        }
        return mapping.get(movement_type, movement_type)

    @staticmethod
    def _movement_color(movement_type: str) -> QBrush:
        colors = {
            "stock_in": QColor("#4ca271"),
            "stock_out": QColor("#d8524f"),
            "adjustment": QColor("#4e8ad2"),
        }
        return QBrush(colors.get(movement_type, QColor("#3c2414")))

    @staticmethod
    def _quantity_color(quantity: int) -> QBrush:
        if quantity > 0:
            return QBrush(QColor("#4ca271"))
        if quantity < 0:
            return QBrush(QColor("#d8524f"))
        return QBrush(QColor("#3c2414"))

    @staticmethod
    def _quantity_background(quantity: int) -> QColor:
        if quantity > 0:
            return QColor("#e6f4ec")
        if quantity < 0:
            return QColor("#fee4d1")
        return QColor("#f3e6d8")
