from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor, QStandardItem, QStandardItemModel
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QGridLayout,
    QGroupBox,
    QLabel,
    QMessageBox,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from app.exceptions import DatabaseConnectionError
from app.models import User
from app.services.inventory_service import InventoryService


class DashboardPage(QWidget):
    def __init__(self, service: InventoryService, user: User) -> None:
        super().__init__()
        self.service = service
        self.user = user
        self.cards: dict[str, QLabel] = {}
        self.orders_model = QStandardItemModel()
        self.low_stock_model = QStandardItemModel()
        self.orders_view = QTableView()
        self.low_stock_view = QTableView()
        self._db_error_shown = False
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(24)
        self.setLayout(layout)

        title = QLabel("Панель управления")
        title.setStyleSheet("font-size: 28px; font-weight: 700; color: #3c2414;")
        layout.addWidget(title)

        subtitle = QLabel("Обзор работы мебельного магазина")
        subtitle.setProperty("role", "caption")
        layout.addWidget(subtitle)

        cards_grid = QGridLayout()
        cards_grid.setSpacing(18)
        layout.addLayout(cards_grid)

        card_specs = [
            ("Всего товаров", "total_products"),
            ("Минимальный запас", "low_stock"),
            ("Поставщики", "total_suppliers"),
            ("Заказы", "total_orders"),
        ]

        for index, (label_text, key) in enumerate(card_specs):
            card = QWidget()
            card.setStyleSheet(
                "background: #fdf9f4;"
                "border: 1px solid #e3d5c5;"
                "border-radius: 18px; padding: 22px;"
            )
            card_layout = QVBoxLayout()
            card_layout.setSpacing(6)
            card_layout.setContentsMargins(0, 0, 0, 0)
            card.setLayout(card_layout)

            label = QLabel(label_text)
            label.setProperty("role", "caption")
            card_layout.addWidget(label)

            value_label = QLabel("—")
            value_label.setStyleSheet("font-size: 32px; font-weight: 700; color: #3c2414;")
            card_layout.addWidget(value_label)
            card_layout.addStretch()

            cards_grid.addWidget(card, index // 2, index % 2)
            self.cards[key] = value_label

        tables_container = QGridLayout()
        tables_container.setSpacing(18)
        layout.addLayout(tables_container)

        tables_container.addWidget(self._build_orders_box(), 0, 0)
        tables_container.addWidget(self._build_low_stock_box(), 0, 1)
        tables_container.setColumnStretch(0, 2)
        tables_container.setColumnStretch(1, 1)
        layout.addStretch()

    def _build_orders_box(self) -> QGroupBox:
        box = QGroupBox("Последние заказы")
        box_layout = QVBoxLayout()
        box_layout.setContentsMargins(16, 16, 16, 16)
        box_layout.setSpacing(12)
        box.setLayout(box_layout)

        subtitle = QLabel("Свежие продажи и статус выполнения")
        subtitle.setProperty("role", "caption")
        box_layout.addWidget(subtitle)

        headers = ["Номер", "Клиент", "Дата", "Статус", "Сумма"]
        self.orders_model.setHorizontalHeaderLabels(headers)
        self.orders_view.setModel(self.orders_model)
        self.orders_view.verticalHeader().setVisible(False)
        self.orders_view.horizontalHeader().setStretchLastSection(True)
        self.orders_view.setAlternatingRowColors(True)
        self.orders_view.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        self.orders_view.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        box_layout.addWidget(self.orders_view)

        return box

    def _build_low_stock_box(self) -> QGroupBox:
        box = QGroupBox("Товары с низким остатком")
        box_layout = QVBoxLayout()
        box_layout.setContentsMargins(16, 16, 16, 16)
        box_layout.setSpacing(12)
        box.setLayout(box_layout)

        subtitle = QLabel("Контролируйте пополнение склада")
        subtitle.setProperty("role", "caption")
        box_layout.addWidget(subtitle)

        headers = ["Товар", "Категория", "Остаток", "Мин."]
        self.low_stock_model.setHorizontalHeaderLabels(headers)
        self.low_stock_view.setModel(self.low_stock_model)
        self.low_stock_view.verticalHeader().setVisible(False)
        self.low_stock_view.horizontalHeader().setStretchLastSection(True)
        self.low_stock_view.setAlternatingRowColors(True)
        self.low_stock_view.setEditTriggers(QTableView.EditTrigger.NoEditTriggers)
        self.low_stock_view.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        box_layout.addWidget(self.low_stock_view)

        return box

    def refresh(self) -> None:
        try:
            metrics = self.service.dashboard_metrics()
        except DatabaseConnectionError as exc:
            self._show_db_error(exc)
            return
        self._db_error_shown = False
        for key, label in self.cards.items():
            label.setText(str(metrics.get(key, 0)))
        self._refresh_orders()
        self._refresh_low_stock()

    def _refresh_orders(self) -> None:
        try:
            orders = self.service.recent_orders(6)
        except DatabaseConnectionError as exc:
            self._show_db_error(exc)
            return
        self.orders_model.setRowCount(0)
        if not orders:
            self._append_placeholder(self.orders_model, 5)
            return
        for order in orders:
            client_name = order.client.name if getattr(order, "client", None) else order.customer_name
            row = [
                QStandardItem(order.order_number),
                QStandardItem(client_name),
                QStandardItem(order.order_date.strftime("%d.%m.%Y")),
                self._status_chip(order.status),
                QStandardItem(f"{order.total_amount:,.2f} ₽"),
            ]
            for idx, item in enumerate(row):
                item.setEditable(False)
                if idx != 3:
                    item.setForeground(QBrush(QColor("#3c2414")))
                alignment = Qt.AlignmentFlag.AlignLeft if idx in (0, 1) else Qt.AlignmentFlag.AlignCenter
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
            self.orders_model.appendRow(row)
        self.orders_view.resizeColumnsToContents()

    def _refresh_low_stock(self) -> None:
        try:
            products = self.service.low_stock_products(6)
        except DatabaseConnectionError as exc:
            self._show_db_error(exc)
            return
        self.low_stock_model.setRowCount(0)
        if not products:
            self._append_placeholder(self.low_stock_model, 4)
            return
        for product in products:
            row = [
                QStandardItem(product.name),
                QStandardItem(product.category.name if product.category else "—"),
                QStandardItem(f"{product.stock_quantity} шт."),
                QStandardItem(str(product.min_stock_level)),
            ]
            for idx, item in enumerate(row):
                item.setEditable(False)
                alignment = Qt.AlignmentFlag.AlignLeft if idx == 0 else Qt.AlignmentFlag.AlignCenter
                item.setData(alignment, Qt.ItemDataRole.TextAlignmentRole)
                if idx == 0:
                    item.setForeground(QBrush(QColor("#3c2414")))
                elif idx == 1:
                    item.setForeground(QBrush(QColor("#7e6a58")))
                else:
                    item.setForeground(QBrush(QColor("#d8524f" if idx == 2 else "#7e6a58")))
                    if idx == 2:
                        item.setBackground(QBrush(QColor("#fee4d1")))
            self.low_stock_model.appendRow(row)
        self.low_stock_view.resizeColumnsToContents()

    def _append_placeholder(self, model: QStandardItemModel, column_count: int) -> None:
        placeholder = QStandardItem("Нет данных")
        placeholder.setForeground(QBrush(QColor("#7e6a58")))
        placeholder.setData(Qt.AlignmentFlag.AlignCenter, Qt.ItemDataRole.TextAlignmentRole)
        row = [placeholder] + [QStandardItem("") for _ in range(column_count - 1)]
        for item in row:
            item.setEditable(False)
            item.setForeground(QBrush(QColor("#7e6a58")))
            item.setData(Qt.AlignmentFlag.AlignCenter, Qt.ItemDataRole.TextAlignmentRole)
        model.appendRow(row)

    def _status_chip(self, status: str) -> QStandardItem:
        mapping = {
            "fulfilled": ("Выполнен", "#2f855a", "#e6f4ec"),
            "processing": ("В обработке", "#b7791f", "#fdf0d9"),
            "delivery": ("Доставка", "#2b6cb0", "#e1effa"),
            "pending": ("Ожидает", "#c05621", "#fee4d1"),
        }
        text, fg, bg = mapping.get(status, (status.title() if status else "—", "#7e6a58", "#efe4d7"))
        item = QStandardItem(text)
        item.setForeground(QBrush(QColor(fg)))
        item.setBackground(QBrush(QColor(bg)))
        item.setEditable(False)
        item.setData(Qt.AlignmentFlag.AlignCenter, Qt.ItemDataRole.TextAlignmentRole)
        return item

    def _show_db_error(self, exc: DatabaseConnectionError) -> None:
        if self._db_error_shown:
            return
        for label in self.cards.values():
            label.setText("—")
        self.orders_model.setRowCount(0)
        self.low_stock_model.setRowCount(0)
        self._append_placeholder(self.orders_model, 5)
        self._append_placeholder(self.low_stock_model, 4)
        QMessageBox.critical(self, "Ошибка подключения к БД", str(exc))
        self._db_error_shown = True
