from __future__ import annotations

from decimal import Decimal

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QLabel,
    QSplitter,
    QTableView,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QBrush, QColor, QStandardItem, QStandardItemModel

from app.models import SalesOrder, SalesOrderItem
from app.services.inventory_service import InventoryService


class OrdersPage(QWidget):
    def __init__(self, service: InventoryService) -> None:
        super().__init__()
        self.service = service
        self.orders_model = QStandardItemModel()
        self.items_model = QStandardItemModel()
        self.orders_table = QTableView()
        self.items_table = QTableView()
        self.orders: list[SalesOrder] = []

        self._build_ui()
        self.orders_model.setRowCount(0)
        self.items_model.setRowCount(0)

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)
        self.setLayout(layout)

        title = QLabel("Заказы клиентов")
        title.setStyleSheet("font-size: 26px; font-weight: 700;")
        layout.addWidget(title)

        splitter = QSplitter(Qt.Orientation.Vertical)
        layout.addWidget(splitter, 1)

        orders_container = QWidget()
        orders_layout = QVBoxLayout()
        orders_layout.setContentsMargins(0, 0, 0, 0)
        orders_container.setLayout(orders_layout)

        orders_caption = QLabel("Список заказов")
        orders_caption.setProperty("role", "caption")
        orders_layout.addWidget(orders_caption)

        self.orders_model.setHorizontalHeaderLabels(
            ["Номер", "Клиент", "Дата", "Товары", "Сумма", "Статус", "Адрес доставки"]
        )
        self.orders_table.setModel(self.orders_model)
        self.orders_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.orders_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.orders_table.verticalHeader().setVisible(False)
        self.orders_table.horizontalHeader().setStretchLastSection(True)
        self.orders_table.setAlternatingRowColors(True)
        self.orders_table.selectionModel().selectionChanged.connect(self._on_order_selected)
        orders_layout.addWidget(self.orders_table, 1)
        splitter.addWidget(orders_container)

        items_container = QWidget()
        items_layout = QVBoxLayout()
        items_layout.setContentsMargins(0, 0, 0, 0)
        items_container.setLayout(items_layout)

        items_caption = QLabel("Позиции заказа")
        items_caption.setProperty("role", "caption")
        items_layout.addWidget(items_caption)

        self.items_model.setHorizontalHeaderLabels(
            ["Товар", "Количество", "Цена", "Скидка", "Сумма"]
        )
        self.items_table.setModel(self.items_model)
        self.items_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.items_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.horizontalHeader().setStretchLastSection(True)
        self.items_table.setAlternatingRowColors(True)
        items_layout.addWidget(self.items_table, 1)
        splitter.addWidget(items_container)

    def refresh(self) -> None:
        self.orders = self.service.list_orders()
        self.orders_model.setRowCount(0)
        for order in self.orders:
            quantities = sum(item.quantity for item in order.items)
            client_name = order.client.name if getattr(order, "client", None) else order.customer_name
            row = [
                QStandardItem(order.order_number),
                QStandardItem(client_name),
                QStandardItem(order.order_date.strftime("%d.%m.%Y")),
                QStandardItem(f"{quantities} шт."),
                QStandardItem(f"{order.total_amount:,.2f} ₽"),
                self._status_item(order.status),
                QStandardItem(order.delivery_address or "—"),
            ]
            for idx, item in enumerate(row):
                item.setEditable(False)
                item.setForeground(QBrush(QColor("#3c2414")))
                alignment = Qt.AlignmentFlag.AlignLeft if idx in (0, 1, 6) else Qt.AlignmentFlag.AlignCenter
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
            self.orders_model.appendRow(row)
        self.orders_table.resizeColumnsToContents()
        if self.orders:
            self.orders_table.selectRow(0)
        else:
            self.items_model.setRowCount(0)

    def _on_order_selected(self, selected, _deselected) -> None:
        rows = selected.indexes()
        if not rows:
            return
        row = rows[0].row()
        if row >= len(self.orders):
            return
        self._populate_items(self.orders[row].items)

    def _populate_items(self, items: list[SalesOrderItem]) -> None:
        self.items_model.setRowCount(0)
        for order_item in items:
            product = order_item.product
            discount_pct = order_item.discount_pct or Decimal("0")
            subtotal = order_item.unit_price * order_item.quantity
            line_total = subtotal * (Decimal("1") - discount_pct / Decimal("100"))
            row = [
                QStandardItem(f"{product.sku} · {product.name}" if product else "—"),
                QStandardItem(f"{order_item.quantity} шт."),
                QStandardItem(f"{order_item.unit_price:,.2f} ₽"),
                QStandardItem(f"{discount_pct:,.2f} %"),
                QStandardItem(f"{line_total:,.2f} ₽"),
            ]
            for idx, cell in enumerate(row):
                cell.setEditable(False)
                cell.setForeground(QBrush(QColor("#3c2414")))
                alignment = Qt.AlignmentFlag.AlignLeft if idx == 0 else Qt.AlignmentFlag.AlignCenter
                cell.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
            self.items_model.appendRow(row)
        self.items_table.resizeColumnsToContents()

    def _status_item(self, status: str) -> QStandardItem:
        mapping = {
            "fulfilled": ("Выполнен", "#2f855a", "#e6f4ec"),
            "processing": ("В обработке", "#b7791f", "#fdf0d9"),
            "delivery": ("Доставка", "#2b6cb0", "#e1effa"),
            "pending": ("Ожидает", "#c05621", "#fee4d1"),
        }
        text, color, background = mapping.get(
            status, (status.title() if status else "—", "#7e6a58", "#f1e4d6")
        )
        item = QStandardItem(text)
        item.setForeground(QBrush(QColor(color)))
        item.setBackground(QBrush(QColor(background)))
        item.setEditable(False)
        item.setData(Qt.AlignmentFlag.AlignCenter, Qt.ItemDataRole.TextAlignmentRole)
        return item
