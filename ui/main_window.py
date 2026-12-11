from typing import List, Tuple

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.exceptions import DatabaseConnectionError
from app.models import User
from app.services.client_service import ClientService
from app.services.inventory_service import InventoryService
from app.services.user_service import UserService
from .pages.clients_page import ClientsPage
from .pages.dashboard_page import DashboardPage
from .pages.inventory_page import InventoryPage
from .pages.orders_page import OrdersPage
from .pages.products_page import ProductsPage
from .pages.reference_page import ReferencePage
from .pages.staff_page import StaffPage


class MainWindow(QMainWindow):
    def __init__(self, current_user: User) -> None:
        super().__init__()
        self.setWindowTitle("Mebel State · Inventory")
        self.setMinimumSize(1280, 800)

        self.service = InventoryService()
        self.client_service = ClientService()
        self.user_service = UserService()
        self.user = current_user
        self.page_widgets: List[Tuple[str, QWidget]] = []
        self._connection_error_shown = False
        self._init_ui()

    def _init_ui(self) -> None:
        root = QWidget()
        root.setObjectName("contentArea")
        root_layout = QHBoxLayout()
        root.setLayout(root_layout)
        root_layout.setContentsMargins(24, 24, 24, 24)
        root_layout.setSpacing(24)

        self.stack = QStackedWidget()
        self.stack.setStyleSheet("QStackedWidget { background-color: transparent; }")

        sidebar = self._create_sidebar()
        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.stack, 1)

        self.setCentralWidget(root)
        self._register_pages()

    def _create_sidebar(self) -> QWidget:
        container = QFrame()
        container.setObjectName("sidebar")
        container.setStyleSheet("#sidebar { background-color: #48301a; border-radius: 20px; }")
        container.setFixedWidth(260)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(24)
        container.setLayout(layout)

        brand = QLabel("Mebel State")
        brand.setObjectName("brandTitle")
        layout.addWidget(brand)

        user_info = QLabel(f"{self.user.full_name}\n({self._role_title(self.user.role)})")
        user_info.setProperty("role", "caption")
        user_info.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(user_info)

        self.nav_list = QListWidget()
        self.nav_list.setObjectName("navList")
        self.nav_list.setSpacing(4)
        self.nav_list.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        self.nav_list.currentRowChanged.connect(self._on_nav_change)
        layout.addWidget(self.nav_list, 1)

        refresh_btn = QPushButton("Обновить данные")
        refresh_btn.clicked.connect(self._refresh_current_page)
        refresh_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout.addWidget(refresh_btn)

        footer = QLabel("Design inspired by Mebel Keeper")
        footer.setProperty("role", "caption")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)

        return container

    def _register_pages(self) -> None:
        self.page_widgets.clear()
        for title, widget in self._build_pages():
            item = QListWidgetItem(title)
            self.nav_list.addItem(item)
            self.stack.addWidget(widget)
            self.page_widgets.append((title, widget))
        if self.page_widgets:
            self.nav_list.setCurrentRow(0)
            self._refresh_current_page()

    def _refresh_current_page(self) -> None:
        widget = self.stack.currentWidget()
        self._refresh_widget(widget)

    def _on_nav_change(self, index: int) -> None:
        if index < 0:
            return
        self.stack.setCurrentIndex(index)
        self._refresh_current_page()

    def _refresh_widget(self, widget: QWidget | None) -> None:
        if not widget:
            return
        refresh = getattr(widget, "refresh", None)
        if callable(refresh):
            try:
                refresh()
                self._connection_error_shown = False
            except DatabaseConnectionError as exc:
                self._show_connection_error(str(exc))

    def _show_connection_error(self, message: str) -> None:
        if self._connection_error_shown:
            return
        QMessageBox.critical(
            self,
            "Ошибка подключения к БД",
            message,
            QMessageBox.StandardButton.Ok,
        )
        self._connection_error_shown = True

    def _build_pages(self) -> List[Tuple[str, QWidget]]:
        pages: List[Tuple[str, QWidget]] = []
        pages.append(("Обзор", DashboardPage(self.service, self.user)))

        can_manage_catalog = self._is_admin()
        pages.append(("Товары", ProductsPage(self.service, allow_edit=can_manage_catalog)))

        if self._is_admin():
            pages.append(("Категории и поставщики", ReferencePage(self.service)))

        pages.append(("Движение запасов", InventoryPage(self.service, allow_record=True)))
        pages.append(("Заказы", OrdersPage(self.service)))
        pages.append(("Клиенты", ClientsPage(self.client_service, allow_manage=self._can_manage_clients())))

        if self._is_admin():
            pages.append(("Сотрудники", StaffPage(self.user_service, current_user=self.user)))

        return pages

    def _is_admin(self) -> bool:
        return self.user.role == "admin"

    def _can_manage_clients(self) -> bool:
        return self.user.role in {"admin", "sales_manager"}

    @staticmethod
    def _role_title(role: str) -> str:
        mapping = {
            "admin": "Администратор",
            "sales_manager": "Менеджер по продажам",
        }
        return mapping.get(role, role)
