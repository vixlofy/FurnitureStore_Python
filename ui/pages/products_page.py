from __future__ import annotations

from typing import List, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QBrush, QColor
from PyQt6.QtWidgets import (
    QDialog,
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
from PyQt6.QtGui import QStandardItem, QStandardItemModel

from app.models import Product
from app.services.inventory_service import InventoryService
from app.ui.dialogs.movement_dialog import MovementDialog
from app.ui.dialogs.product_dialog import ProductDialog


HEADERS = [
    "ID",
    "SKU",
    "Название",
    "Категория",
    "Поставщик",
    "Закупка",
    "Розница",
    "Остаток",
    "Мин. запас",
    "Статус",
]


class ProductsPage(QWidget):
    def __init__(self, service: InventoryService, allow_edit: bool = True) -> None:
        super().__init__()
        self.service = service
        self.allow_edit = allow_edit
        self.products: List[Product] = []
        self.displayed_products: List[Product] = []

        self.search_edit = QLineEdit()
        self.table = QTableView()
        self.model = QStandardItemModel()

        self._build_ui()
        self._populate_table([])

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)
        self.setLayout(layout)

        header = QLabel("Каталог товаров")
        header.setStyleSheet("font-size: 26px; font-weight: 700;")
        layout.addWidget(header)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        layout.addLayout(controls)

        self.search_edit.setPlaceholderText("Поиск по артикулу, названию или описанию…")
        self.search_edit.textChanged.connect(self._on_search)
        controls.addWidget(self.search_edit, 1)

        add_button = QPushButton("Добавить товар")
        add_button.clicked.connect(self._on_add_product)
        add_button.setEnabled(self.allow_edit)
        controls.addWidget(add_button)
        self.add_button = add_button

        self.table.setModel(self.model)
        self.model.setHorizontalHeaderLabels(HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        if self.allow_edit:
            self.table.doubleClicked.connect(self._on_edit_product)
            self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            self.table.customContextMenuRequested.connect(self._open_context_menu)
        else:
            self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table, 1)

    def refresh(self) -> None:
        self.products = self.service.list_products()
        self._populate_table(self.products)

    def _populate_table(self, products: List[Product]) -> None:
        self.displayed_products = list(products)
        self.model.setRowCount(0)
        for product in products:
            row = [
                QStandardItem(str(product.id)),
                QStandardItem(product.sku),
                QStandardItem(product.name),
                QStandardItem(product.category.name if product.category else "—"),
                QStandardItem(product.supplier.name if product.supplier else "—"),
                QStandardItem(f"{product.cost_price:,.2f} ₽"),
                QStandardItem(f"{product.retail_price:,.2f} ₽"),
                QStandardItem(f"{product.stock_quantity} шт."),
                QStandardItem(str(product.min_stock_level)),
                self._status_chip(product.status),
            ]
            for index, item in enumerate(row):
                if index == 0:
                    item.setData(product.id)
                item.setEditable(False)
                if index == len(row) - 1:
                    continue
                item.setForeground(QBrush(QColor("#3c2414")))
                alignment = Qt.AlignmentFlag.AlignLeft if index in (0, 1, 2, 3, 4) else Qt.AlignmentFlag.AlignCenter
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
            # highlight low stock
            if product.stock_quantity <= product.min_stock_level:
                row[7].setForeground(QBrush(QColor("#d8524f")))
                row[7].setBackground(QBrush(QColor("#fee4d1")))
            row[8].setForeground(QBrush(QColor("#7e6a58")))
            self.model.appendRow(row)
        self.table.resizeColumnsToContents()

    def _status_chip(self, status: str) -> QStandardItem:
        mapping = {
            "active": ("Активен", "#2f855a", "#e6f4ec"),
            "archived": ("Архив", "#7e6a58", "#efe4d7"),
            "draft": ("Черновик", "#b7791f", "#fdf0d9"),
        }
        text, fg, bg = mapping.get(status, (status.title() if status else "—", "#7e6a58", "#efe4d7"))
        item = QStandardItem(text)
        item.setForeground(QBrush(QColor(fg)))
        item.setBackground(QBrush(QColor(bg)))
        item.setEditable(False)
        item.setData(Qt.AlignmentFlag.AlignCenter, Qt.ItemDataRole.TextAlignmentRole)
        return item

    def _selected_product(self) -> Optional[Product]:
        selection = self.table.selectionModel().selectedRows()
        if not selection:
            return None
        row = selection[0].row()
        if row >= len(self.displayed_products):
            return None
        return self.displayed_products[row]

    def _on_add_product(self) -> None:
        if not self.allow_edit:
            return
        categories = self.service.list_categories()
        suppliers = self.service.list_suppliers()
        dialog = ProductDialog(categories, suppliers, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            if not payload["sku"] or not payload["name"] or not payload["category_id"]:
                QMessageBox.warning(self, "Ошибка", "Заполните SKU, название и выберите категорию.")
                return
            self.service.create_product(payload)
            self.refresh()

    def _on_edit_product(self) -> None:
        if not self.allow_edit:
            return
        product = self._selected_product()
        if not product:
            return
        categories = self.service.list_categories()
        suppliers = self.service.list_suppliers()
        dialog = ProductDialog(categories, suppliers, product=product, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            self.service.update_product(product.id, payload)
            self.refresh()

    def _on_delete_product(self) -> None:
        if not self.allow_edit:
            return
        product = self._selected_product()
        if not product:
            return
        confirm = QMessageBox.question(
            self,
            "Удалить товар",
            f"Действительно удалить «{product.name}»?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if confirm == QMessageBox.StandardButton.Yes:
            self.service.delete_product(product.id)
            self.refresh()

    def _on_record_movement(self) -> None:
        if not self.allow_edit:
            return
        product = self._selected_product()
        if not product:
            return
        dialog = MovementDialog(product.id, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            self.service.record_movement(payload)
            self.refresh()

    def _open_context_menu(self, pos) -> None:
        product = self._selected_product()
        menu = QMenu(self)
        edit_action = QAction("Редактировать", self)
        edit_action.triggered.connect(self._on_edit_product)
        menu.addAction(edit_action)

        delete_action = QAction("Удалить", self)
        delete_action.triggered.connect(self._on_delete_product)
        menu.addAction(delete_action)

        movement_action = QAction("Операция склада", self)
        movement_action.triggered.connect(self._on_record_movement)
        menu.addAction(movement_action)

        menu.exec(self.table.viewport().mapToGlobal(pos))

    def _on_search(self, text: str) -> None:
        text = text.strip()
        if not text:
            self._populate_table(self.products)
            return
        results = self.service.search_products(text)
        self._populate_table(results)
