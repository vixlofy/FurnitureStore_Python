from __future__ import annotations

from typing import List, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableView,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QBrush, QColor, QStandardItem, QStandardItemModel

from app.models import Category, Supplier
from app.services.inventory_service import InventoryService
from app.ui.dialogs.category_dialog import CategoryDialog
from app.ui.dialogs.supplier_dialog import SupplierDialog
from app.exceptions import DatabaseConnectionError


class ReferencePage(QWidget):
    def __init__(self, service: InventoryService) -> None:
        super().__init__()
        self.service = service
        self.tabs: QTabWidget | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(24)
        self.setLayout(layout)

        title = QLabel("Справочники")
        title.setStyleSheet("font-size: 26px; font-weight: 700;")
        layout.addWidget(title)

        self.tabs = QTabWidget()
        self.tabs.addTab(CategoriesTab(self.service), "Категории")
        self.tabs.addTab(SuppliersTab(self.service), "Поставщики")
        layout.addWidget(self.tabs)

    def refresh(self) -> None:
        if not self.tabs:
            return
        for index in range(self.tabs.count()):
            tab = self.tabs.widget(index)
            refresh = getattr(tab, "refresh", None)
            if callable(refresh):
                refresh()


class CategoriesTab(QWidget):
    def __init__(self, service: InventoryService) -> None:
        super().__init__()
        self.service = service
        self.model = QStandardItemModel()
        self.table = QTableView()
        self._categories: List[Category] = []
        self._build_ui()
        self.model.setRowCount(0)

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        self.setLayout(layout)

        buttons = QHBoxLayout()
        add_btn = QPushButton("Добавить категорию")
        add_btn.clicked.connect(self._on_add)
        buttons.addWidget(add_btn)

        edit_btn = QPushButton("Редактировать")
        edit_btn.clicked.connect(self._on_edit)
        buttons.addWidget(edit_btn)

        delete_btn = QPushButton("Удалить")
        delete_btn.clicked.connect(self._on_delete)
        buttons.addWidget(delete_btn)
        buttons.addStretch()
        layout.addLayout(buttons)

        self.model.setHorizontalHeaderLabels(["ID", "Название", "Описание"])
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table, 1)

    def refresh(self) -> None:
        try:
            self._categories = self.service.list_categories()
        except DatabaseConnectionError as exc:
            self._show_error(exc)
            return
        self.model.setRowCount(0)
        for category in self._categories:
            row = [
                QStandardItem(str(category.id)),
                QStandardItem(category.name),
                QStandardItem(category.description or "—"),
            ]
            for index, item in enumerate(row):
                item.setEditable(False)
                item.setForeground(QBrush(QColor("#3c2414")))
                alignment = Qt.AlignmentFlag.AlignCenter if index != 1 else Qt.AlignmentFlag.AlignLeft
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
                if index == 2:
                    item.setForeground(QBrush(QColor("#7e6a58")))
            self.model.appendRow(row)
        self.table.resizeColumnsToContents()

    def _selected_category_id(self) -> Optional[int]:
        selection = self.table.selectionModel().selectedRows()
        if not selection:
            return None
        return int(self.model.item(selection[0].row(), 0).text())

    def _on_add(self) -> None:
        dialog = CategoryDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            if not payload["name"]:
                QMessageBox.warning(self, "Ошибка", "Введите название категории.")
                return
            try:
                self.service.create_category(payload)
            except DatabaseConnectionError as exc:
                self._show_error(exc)
                return
            self.refresh()

    def _on_edit(self) -> None:
        category_id = self._selected_category_id()
        if not category_id:
            return
        category = next((c for c in self._categories if c.id == category_id), None)
        if not category:
            return
        dialog = CategoryDialog(category, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            try:
                self.service.update_category(category.id, payload)
            except DatabaseConnectionError as exc:
                self._show_error(exc)
                return
            self.refresh()

    def _on_delete(self) -> None:
        category_id = self._selected_category_id()
        if not category_id:
            return
        confirm = QMessageBox.question(
            self,
            "Удалить категорию",
            "Удалить выбранную категорию?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                self.service.delete_category(category_id)
            except DatabaseConnectionError as exc:
                self._show_error(exc)
                return
            self.refresh()

    def _show_error(self, exc: DatabaseConnectionError) -> None:
        QMessageBox.critical(self, "Ошибка подключения к БД", str(exc))


class SuppliersTab(QWidget):
    def __init__(self, service: InventoryService) -> None:
        super().__init__()
        self.service = service
        self.model = QStandardItemModel()
        self.table = QTableView()
        self._suppliers: List[Supplier] = []
        self._build_ui()
        self.model.setRowCount(0)

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        self.setLayout(layout)

        buttons = QHBoxLayout()
        add_btn = QPushButton("Добавить поставщика")
        add_btn.clicked.connect(self._on_add)
        buttons.addWidget(add_btn)

        edit_btn = QPushButton("Редактировать")
        edit_btn.clicked.connect(self._on_edit)
        buttons.addWidget(edit_btn)

        delete_btn = QPushButton("Удалить")
        delete_btn.clicked.connect(self._on_delete)
        buttons.addWidget(delete_btn)
        buttons.addStretch()
        layout.addLayout(buttons)

        headers = ["ID", "Название", "Email", "Телефон", "Город", "Страна"]
        self.model.setHorizontalHeaderLabels(headers)
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table, 1)

    def refresh(self) -> None:
        try:
            self._suppliers = self.service.list_suppliers()
        except DatabaseConnectionError as exc:
            self._show_error(exc)
            return
        self.model.setRowCount(0)
        for supplier in self._suppliers:
            row = [
                QStandardItem(str(supplier.id)),
                QStandardItem(supplier.name),
                QStandardItem(supplier.contact_email or "—"),
                QStandardItem(supplier.contact_phone or "—"),
                QStandardItem(supplier.city or "—"),
                QStandardItem(supplier.country or "—"),
            ]
            for index, item in enumerate(row):
                item.setEditable(False)
                item.setForeground(QBrush(QColor("#3c2414")))
                alignment = Qt.AlignmentFlag.AlignCenter if index != 1 else Qt.AlignmentFlag.AlignLeft
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
                if index in (2, 3, 4, 5):
                    item.setForeground(QBrush(QColor("#7e6a58")))
            self.model.appendRow(row)
        self.table.resizeColumnsToContents()

    def _selected_supplier_id(self) -> Optional[int]:
        selection = self.table.selectionModel().selectedRows()
        if not selection:
            return None
        return int(self.model.item(selection[0].row(), 0).text())

    def _on_add(self) -> None:
        dialog = SupplierDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            if not payload["name"]:
                QMessageBox.warning(self, "Ошибка", "Введите название поставщика.")
                return
            try:
                self.service.create_supplier(payload)
            except DatabaseConnectionError as exc:
                self._show_error(exc)
                return
            self.refresh()

    def _on_edit(self) -> None:
        supplier_id = self._selected_supplier_id()
        if not supplier_id:
            return
        supplier = next((s for s in self._suppliers if s.id == supplier_id), None)
        if not supplier:
            return
        dialog = SupplierDialog(supplier, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payload = dialog.payload()
            try:
                self.service.update_supplier(supplier.id, payload)
            except DatabaseConnectionError as exc:
                self._show_error(exc)
                return
            self.refresh()

    def _on_delete(self) -> None:
        supplier_id = self._selected_supplier_id()
        if not supplier_id:
            return
        confirm = QMessageBox.question(
            self,
            "Удалить поставщика",
            "Удалить выбранного поставщика?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                self.service.delete_supplier(supplier_id)
            except DatabaseConnectionError as exc:
                self._show_error(exc)
                return
            self.refresh()

    def _show_error(self, exc: DatabaseConnectionError) -> None:
        QMessageBox.critical(self, "Ошибка подключения к БД", str(exc))
