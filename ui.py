from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtGui import QFont, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from constants import APP_NAME, JOKERS, RANKS, SUITS, TOTAL_CARDS
from models import CardRecord


class TitleBar(QFrame):

    def __init__(
        self,
        title,
        subtitle="",
        show_mini_toggle=False,
        show_minimize=False,
        show_maximize=False,
        show_close=True,
        parent=None,
    ):
        super().__init__(parent)
        self._dragging = False
        self._drag_offset = QPoint()
        self.max_button = None
        self.mini_button = None

        self.setObjectName("TitleBar")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 12, 12, 12)
        layout.setSpacing(8)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        title_label = QLabel(title)
        title_label.setObjectName("HeaderTitle")
        text_layout.addWidget(title_label)

        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("HeaderDesc")
            subtitle_label.setWordWrap(True)
            text_layout.addWidget(subtitle_label)

        layout.addLayout(text_layout, 1)

        self.pin_button = self._create_title_button("置顶", width=74, checkable=True)
        layout.addWidget(self.pin_button)

        if show_mini_toggle:
            self.mini_button = self._create_title_button("小窗", width=88)
            layout.addWidget(self.mini_button)

        self.min_button = None
        if show_minimize:
            self.min_button = self._create_title_button("－", width=42)
            layout.addWidget(self.min_button)

        if show_maximize:
            self.max_button = self._create_title_button("□", width=42)
            layout.addWidget(self.max_button)

        self.close_button = None
        if show_close:
            self.close_button = self._create_title_button("✕", width=42, destructive=True)
            layout.addWidget(self.close_button)

    def _create_title_button(self, text, width, checkable=False, destructive=False):
        button = QPushButton(text)
        button.setCheckable(checkable)
        button.setMinimumSize(width, 34)
        button.setProperty("titleButton", True)
        button.setProperty("destructive", destructive)
        return button

    def set_maximized(self, maximized):
        if self.max_button is not None:
            self.max_button.setText("❐" if maximized else "□")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self.window().isMaximized():
            self._dragging = True
            self._drag_offset = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging and event.buttons() & Qt.MouseButton.LeftButton and not self.window().isMaximized():
            self.window().move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._dragging = False
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.max_button is not None:
            window = self.window()
            if hasattr(window, "toggle_maximized"):
                window.toggle_maximized()
                event.accept()
                return

        super().mouseDoubleClickEvent(event)


class QuickInputWindow(QWidget):

    def __init__(self, owner):
        super().__init__()
        self.owner = owner
        self.suit_buttons = {}
        self.rank_buttons = {}
        self.joker_buttons = {}
        self.title_bar = None

        self.setWindowTitle(f"{APP_NAME} - 小窗")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowFlag(Qt.WindowType.Tool, True)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)

        self.setMinimumSize(360, 420)
        self.resize(400, 420)
        self.setStyleSheet(
            """
            QWidget {
                font-family: 'Microsoft YaHei UI';
                color: #0f172a;
            }

            QFrame#MiniWindowRoot {
                background: #eef2ff;
                border: 1px solid #cbd5e1;
                border-radius: 18px;
            }
            QFrame#TitleBar {
                background: transparent;
                border-radius: 0;
            }
            QLabel#HeaderTitle {
                color: #0f172a;
                font-size: 18px;
                font-weight: 700;
            }
            QLabel#HeaderDesc {
                color: #64748b;
                font-size: 11px;
            }

            QPushButton {
                border: none;
                border-radius: 10px;
                background: #e2e8f0;
                padding: 10px 12px;
            }
            QPushButton:hover {
                background: #cbd5e1;
            }
            QPushButton:disabled {
                background: #bfdbfe;
                color: #1d4ed8;
            }
            QPushButton[titleButton="true"] {
                background: transparent;
                color: #334155;
                border-radius: 9px;
                padding: 6px 10px;
                font-weight: 600;
            }
            QPushButton[titleButton="true"]:hover {
                background: rgba(148, 163, 184, 0.16);
            }
            QPushButton[titleButton="true"]:checked,
            QPushButton[titleButton="true"][active="true"] {
                color: #2563eb;
                font-weight: 700;
            }
            QPushButton[destructive="true"] {
                background: transparent;
                color: #334155;
            }
            QPushButton[destructive="true"]:hover {
                background: rgba(239, 68, 68, 0.14);
                color: #dc2626;
            }

            """
        )
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(8, 8, 8, 8)
        outer.setSpacing(0)

        root = QFrame()
        root.setObjectName("MiniWindowRoot")
        outer.addWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(12)

        self.title_bar = TitleBar(
            "快速录入小窗",
            "仅显示录入按钮",
            show_close=True,
            parent=self,
        )
        self.title_bar.pin_button.toggled.connect(self.owner.toggle_mini_always_on_top)

        self.title_bar.close_button.clicked.connect(self.hide)
        layout.addWidget(self.title_bar)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(4, 4, 4, 4)
        content_layout.setSpacing(8)

        suit_grid = QGridLayout()
        suit_grid.setHorizontalSpacing(8)
        suit_grid.setVerticalSpacing(8)

        for index, suit in enumerate(SUITS):
            button = QPushButton(suit)
            button.setFont(QFont("Microsoft YaHei UI", 14, 700))
            button.setMinimumHeight(48)
            button.clicked.connect(lambda _checked=False, value=suit: self.owner.select_suit(value))
            suit_grid.addWidget(button, 0, index)
            self.suit_buttons[suit] = button

        content_layout.addLayout(suit_grid)

        rank_grid = QGridLayout()
        rank_grid.setHorizontalSpacing(8)
        rank_grid.setVerticalSpacing(8)

        for index, rank in enumerate(RANKS):
            row = index // 4
            column = index % 4
            button = QPushButton(rank)
            button.setMinimumHeight(50)
            button.clicked.connect(lambda _checked=False, value=rank: self.owner.add_rank(value))
            rank_grid.addWidget(button, row, column)
            self.rank_buttons[rank] = button

        joker_container = QWidget()
        joker_layout = QHBoxLayout(joker_container)
        joker_layout.setContentsMargins(0, 0, 0, 0)
        joker_layout.setSpacing(8)

        for joker in JOKERS:
            button = QPushButton(joker)
            button.setMinimumHeight(50)
            button.clicked.connect(lambda _checked=False, value=joker: self.owner.add_joker(value))
            joker_layout.addWidget(button, 1)
            self.joker_buttons[joker] = button

        joker_row = (len(RANKS) - 1) // 4
        rank_grid.addWidget(joker_container, joker_row, 1, 1, 3)

        content_layout.addLayout(rank_grid)
        content_layout.addStretch(1)
        layout.addWidget(content, 1)

    def apply_on_top(self, enabled):
        was_visible = self.isVisible()
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, enabled)
        if was_visible:
            self.show()
            self.raise_()
            self.activateWindow()

    def refresh_ui(self):
        self.owner._update_quick_input_buttons(
            self.suit_buttons,
            self.rank_buttons,
            self.joker_buttons,
        )

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh_ui()
        self.owner._sync_window_buttons()

    def hideEvent(self, event):
        super().hideEvent(event)
        self.owner._sync_window_buttons()


class CardTrackerApp(QMainWindow):

    def __init__(self):
        super().__init__()
        self.record = CardRecord()
        self.suit_buttons = {}
        self.rank_buttons = {}
        self.joker_buttons = {}
        self.overview_buttons = {}
        self.card_list = None
        self.summary_label = None
        self.detail_label = None
        self.title_bar = None
        self.pin_button = None
        self.mini_window_button = None
        self.mini_window = None
        self.main_always_on_top = False
        self.mini_always_on_top = False

        self.setWindowTitle(APP_NAME)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)

        self.resize(1280, 720)
        self.setMinimumSize(1120, 720)
        self._build_ui()
        self._bind_shortcuts()
        self.refresh_ui("已加载本地收集进度")

    def _build_ui(self):
        self.setStyleSheet(
            """
            QMainWindow {
                background: transparent;
            }

            QWidget {
                font-family: 'Microsoft YaHei UI';
                color: #0f172a;
            }
            QWidget#WindowRoot {
                background: #eef2ff;
                border: 1px solid #cbd5e1;
                border-radius: 20px;
            }
            QFrame#TitleBar {
                background: transparent;
                border-radius: 18px;
            }
            QGroupBox {
                background: #ffffff;
                border: 1px solid #dbe4ff;
                border-radius: 14px;
                margin-top: 12px;
                font-size: 14px;
                font-weight: 600;
                padding-top: 12px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
            }
            QLabel#HeaderTitle {
                color: #0f172a;
                font-size: 22px;
                font-weight: 700;
            }
            QLabel#HeaderDesc {
                color: #64748b;
                font-size: 12px;
            }

            QLabel#SummaryLabel {
                font-size: 15px;
                font-weight: 600;
            }
            QLabel#MutedLabel {
                color: #475569;
                font-size: 12px;
            }
            QPushButton {
                border: none;
                border-radius: 10px;
                background: #e2e8f0;
                padding: 10px 12px;
            }
            QPushButton:hover {
                background: #cbd5e1;
            }
            QPushButton:disabled {
                background: #bfdbfe;
                color: #1d4ed8;
            }
            QPushButton[titleButton="true"] {
                background: transparent;
                color: #334155;
                border-radius: 9px;
                padding: 6px 10px;
                font-weight: 600;
            }
            QPushButton[titleButton="true"]:hover {
                background: rgba(148, 163, 184, 0.16);
            }
            QPushButton[titleButton="true"]:checked,
            QPushButton[titleButton="true"][active="true"] {
                color: #2563eb;
                font-weight: 700;
            }
            QPushButton[destructive="true"] {
                background: transparent;
                color: #334155;
            }
            QPushButton[destructive="true"]:hover {
                background: rgba(239, 68, 68, 0.14);
                color: #dc2626;
            }
            QListWidget {

                border: 1px solid #dbe4ff;
                border-radius: 10px;
                background: #f8fafc;
                padding: 6px;
                font-family: Consolas;
                font-size: 12px;
            }
            QListWidget::item {
                padding: 8px;
                border-radius: 8px;
            }
            QListWidget::item:selected {
                background: #bfdbfe;
                color: #0f172a;
            }

            """
        )

        central = QWidget()
        central.setObjectName("WindowRoot")
        self.setCentralWidget(central)

        outer = QVBoxLayout(central)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(16)

        self.title_bar = self._build_title_bar()
        outer.addWidget(self.title_bar)

        body = QHBoxLayout()
        body.setSpacing(12)
        outer.addLayout(body, 1)

        left_column = QVBoxLayout()
        left_column.setSpacing(12)
        body.addLayout(left_column, 2)

        right_column = QVBoxLayout()
        right_column.setSpacing(12)
        body.addLayout(right_column, 3)

        left_column.addWidget(self._build_summary_panel())
        left_column.addWidget(self._build_input_panel(), 1)

        right_column.addWidget(self._build_overview_panel(), 3)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(12)
        bottom_row.addWidget(self._build_action_group(), 1)
        bottom_row.addWidget(self._build_card_panel(), 1)
        right_column.addLayout(bottom_row, 2)


    def _build_title_bar(self):
        title_bar = TitleBar(
            APP_NAME,
            "用于三角洲行动局内带出卡牌时，快速勾选已收集内容，并自动保存本地进度。",
            show_mini_toggle=True,
            show_minimize=True,
            show_maximize=True,
            show_close=True,
            parent=self,
        )
        title_bar.pin_button.toggled.connect(self.toggle_main_always_on_top)

        title_bar.mini_button.clicked.connect(self.toggle_mini_window)
        title_bar.min_button.clicked.connect(self.showMinimized)
        title_bar.max_button.clicked.connect(self.toggle_maximized)
        title_bar.close_button.clicked.connect(self.close)

        self.pin_button = title_bar.pin_button
        self.mini_window_button = title_bar.mini_button
        return title_bar

    def _build_summary_panel(self):
        box = QGroupBox("局内速查")
        layout = QVBoxLayout(box)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(10)

        self.summary_label = QLabel()
        self.summary_label.setObjectName("SummaryLabel")
        self.summary_label.setWordWrap(True)

        self.detail_label = QLabel()
        self.detail_label.setObjectName("MutedLabel")
        self.detail_label.setWordWrap(True)

        layout.addWidget(self.summary_label)
        layout.addWidget(self.detail_label)
        return box

    def _build_input_panel(self):
        box = QGroupBox("快速录入")
        layout = QVBoxLayout(box)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(12)

        layout.addWidget(self._make_section_label("花色"))
        suit_grid = QGridLayout()
        suit_grid.setHorizontalSpacing(8)
        suit_grid.setVerticalSpacing(8)

        for index, suit in enumerate(SUITS):
            button = QPushButton(suit)
            button.setFont(QFont("Microsoft YaHei UI", 14, 700))
            button.setMinimumHeight(52)
            button.clicked.connect(lambda _checked=False, value=suit: self.select_suit(value))
            suit_grid.addWidget(button, 0, index)
            self.suit_buttons[suit] = button

        layout.addLayout(suit_grid)
        layout.addWidget(self._make_section_label("点数"))

        rank_grid = QGridLayout()
        rank_grid.setHorizontalSpacing(8)
        rank_grid.setVerticalSpacing(8)

        for index, rank in enumerate(RANKS):
            row = index // 4
            column = index % 4
            button = QPushButton(rank)
            button.setMinimumHeight(52)
            button.clicked.connect(lambda _checked=False, value=rank: self.add_rank(value))
            rank_grid.addWidget(button, row, column)
            self.rank_buttons[rank] = button

        joker_container = QWidget()
        joker_layout = QHBoxLayout(joker_container)
        joker_layout.setContentsMargins(0, 0, 0, 0)
        joker_layout.setSpacing(8)

        for joker in JOKERS:
            button = QPushButton(joker)
            button.setMinimumHeight(52)
            button.clicked.connect(lambda _checked=False, value=joker: self.add_joker(value))
            joker_layout.addWidget(button, 1)
            self.joker_buttons[joker] = button

        joker_row = (len(RANKS) - 1) // 4
        rank_grid.addWidget(joker_container, joker_row, 1, 1, 3)

        layout.addLayout(rank_grid)
        layout.addStretch(1)
        return box

    def _make_section_label(self, text):
        label = QLabel(text)
        label.setObjectName("MutedLabel")
        label.setStyleSheet("color:#64748b; font-size:13px; font-weight:600; padding:2px 0;")
        return label

    def _build_action_group(self):
        box = QGroupBox("快捷操作")
        layout = QVBoxLayout(box)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(12)

        actions = [
            ("撤销上一步", self.undo_last),
            ("删除选中", self.remove_selected),
            ("清空全部", self.clear_all),
        ]

        for text, handler in actions:
            button = QPushButton(text)
            button.setMinimumHeight(54)
            button.clicked.connect(handler)
            layout.addWidget(button)

        layout.addStretch(1)
        return box

    def _build_overview_panel(self):
        box = QGroupBox("全套卡牌总览")
        layout = QVBoxLayout(box)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(12)

        tip = QLabel("点击任意卡牌即可切换收集状态；已收集为蓝色，未收集为灰色。")
        tip.setObjectName("MutedLabel")
        layout.addWidget(tip)

        grid = QGridLayout()
        grid.setHorizontalSpacing(6)
        grid.setVerticalSpacing(6)

        suit_header = self._make_grid_label("花色", muted=True)
        grid.addWidget(suit_header, 0, 0)

        for column, rank in enumerate(RANKS, start=1):
            grid.addWidget(self._make_grid_label(rank, muted=True), 0, column)

        for row, suit in enumerate(SUITS, start=1):
            grid.addWidget(self._make_grid_label(suit, bold=True), row, 0)

            for column, rank in enumerate(RANKS, start=1):
                card = f"{suit}{rank}"
                button = QPushButton(rank)
                button.setMinimumHeight(32)
                button.clicked.connect(lambda _checked=False, value=card: self.toggle_card(value))
                grid.addWidget(button, row, column)
                self.overview_buttons[card] = button

        joker_row = len(SUITS) + 1
        grid.addWidget(self._make_grid_label("王", bold=True), joker_row, 0)

        joker_container = QWidget()
        joker_layout = QHBoxLayout(joker_container)
        joker_layout.setContentsMargins(0, 0, 0, 0)
        joker_layout.setSpacing(10)

        for joker in JOKERS:
            button = QPushButton(joker)
            button.setMinimumHeight(32)
            button.clicked.connect(lambda _checked=False, value=joker: self.toggle_card(value))
            joker_layout.addWidget(button, 1)
            self.overview_buttons[joker] = button

        grid.addWidget(joker_container, joker_row, 1, 1, len(RANKS))

        layout.addLayout(grid)
        layout.addStretch(1)
        return box

    def _build_card_panel(self):
        box = QGroupBox("已收集列表")
        layout = QVBoxLayout(box)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(12)

        tip = QLabel("双击或选中后按 Delete 可移除；Ctrl+Z 撤销。")
        tip.setObjectName("MutedLabel")
        layout.addWidget(tip)

        self.card_list = QListWidget()
        self.card_list.itemDoubleClicked.connect(lambda _item: self.remove_selected())
        layout.addWidget(self.card_list, 1)
        return box

    def _bind_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+Z"), self, activated=self.undo_last)
        QShortcut(QKeySequence(Qt.Key.Key_Delete), self, activated=self.remove_selected)
        QShortcut(QKeySequence("Ctrl+Delete"), self, activated=self.clear_all)
        QShortcut(QKeySequence("F9"), self, activated=self.toggle_mini_window)
        QShortcut(QKeySequence("F10"), self, activated=lambda: self.pin_button.toggle())

    def _make_grid_label(self, text, muted=False, bold=False):
        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        weight = 700 if bold or muted else 500
        label.setFont(QFont("Microsoft YaHei UI", 10, weight))
        color = "#64748b" if muted else "#0f172a"
        label.setStyleSheet(f"background:#ffffff; color:{color}; padding:6px; border-radius:8px;")
        return label

    def _set_button_color(self, button, selected, compact=False):
        if selected:
            background = "#2563eb"
            hover = "#1d4ed8"
            color = "#ffffff"
        else:
            background = "#e2e8f0"
            hover = "#cbd5e1"
            color = "#0f172a"

        padding = "6px 8px" if compact else "10px 12px"
        button.setStyleSheet(
            f"QPushButton {{background:{background}; color:{color}; border:none; border-radius:10px; padding:{padding};}}"
            f"QPushButton:hover {{background:{hover};}}"
        )

    def _update_quick_input_buttons(self, suit_buttons, rank_buttons, joker_buttons):
        current_suit = self.record.get_current_suit()

        for suit, button in suit_buttons.items():
            self._set_button_color(button, suit == current_suit)

        for rank, button in rank_buttons.items():
            card = f"{current_suit}{rank}"
            exists = self.record.exists(card)
            button.setDisabled(exists)
            if exists:
                button.setStyleSheet("")
            else:
                self._set_button_color(button, False)

        for joker, button in joker_buttons.items():
            exists = self.record.exists(joker)
            button.setDisabled(exists)
            if exists:
                button.setStyleSheet("")
            else:
                self._set_button_color(button, False)

    def _refresh_title_button_style(self, button, active=False, checked=None):
        if button is None:
            return

        if checked is not None and button.isCheckable():
            button.blockSignals(True)
            button.setChecked(checked)
            button.blockSignals(False)

        button.setProperty("active", active)
        style = button.style()
        style.unpolish(button)
        style.polish(button)
        button.update()

    def _update_pin_button(self, button, enabled):
        if button is None:
            return

        button.setText("取消置顶" if enabled else "置顶")
        self._refresh_title_button_style(button, active=enabled, checked=enabled)

    def _sync_window_buttons(self):
        self._update_pin_button(self.pin_button, self.main_always_on_top)

        if self.mini_window_button is not None:
            visible = self.mini_window is not None and self.mini_window.isVisible()
            self.mini_window_button.setText("关闭小窗" if visible else "小窗")
            self._refresh_title_button_style(self.mini_window_button, active=visible)


        if self.title_bar is not None:
            self.title_bar.set_maximized(self.isMaximized())

        if self.mini_window is not None and self.mini_window.title_bar is not None:
            self._update_pin_button(self.mini_window.title_bar.pin_button, self.mini_always_on_top)

    def _apply_on_top(self, widget, enabled):
        was_visible = widget.isVisible()
        was_maximized = hasattr(widget, "isMaximized") and widget.isMaximized()
        widget.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, enabled)
        if was_visible:
            if was_maximized:
                widget.showMaximized()
            else:
                widget.show()
            widget.raise_()
            widget.activateWindow()

    def toggle_main_always_on_top(self, checked):
        self.main_always_on_top = checked
        self._apply_on_top(self, checked)
        self.refresh_ui("已开启主窗口置顶" if checked else "已关闭主窗口置顶")

    def toggle_mini_always_on_top(self, checked):
        self.mini_always_on_top = checked

        if self.mini_window is not None:
            self.mini_window.apply_on_top(checked)

        self.refresh_ui("已开启小窗置顶" if checked else "已关闭小窗置顶")

    def toggle_maximized(self):

        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
        self._sync_window_buttons()

    def toggle_mini_window(self):
        if self.mini_window is None:
            self.mini_window = QuickInputWindow(self)
            self.mini_window.apply_on_top(self.mini_always_on_top)

        if self.mini_window.isVisible():
            self.mini_window.hide()
            self.refresh_ui("已关闭快速录入小窗")
            return

        self.mini_window.apply_on_top(self.mini_always_on_top)
        self.mini_window.show()
        self.mini_window.raise_()
        self.mini_window.activateWindow()
        self.refresh_ui("已打开快速录入小窗")


    def select_suit(self, suit):
        self.record.set_current_suit(suit)
        self.refresh_ui(f"当前录入花色已切换为 {suit}")

    def add_rank(self, rank):
        suit = self.record.get_current_suit()
        card = f"{suit}{rank}"

        if self.record.add_card(suit, rank):
            self.refresh_ui(f"已标记收集 {card}")
            return

        self.refresh_ui(f"{card} 已经收集过")

    def add_joker(self, joker):
        if self.record.add_joker(joker):
            self.refresh_ui(f"已标记收集 {joker}")
            return

        self.refresh_ui(f"{joker} 已经收集过")

    def toggle_card(self, card):
        if self.record.exists(card):
            self.record.remove_card(card)
            self.refresh_ui(f"已取消 {card} 的收集标记")
            return

        if card in JOKERS:
            self.record.add_joker(card)
        else:
            self.record.add_card(card[0], card[1:])
            self.record.set_current_suit(card[0])

        self.refresh_ui(f"已标记收集 {card}")

    def undo_last(self):
        card = self.record.undo()
        if card is None:
            self.refresh_ui("当前没有可撤销的记录")
            return

        self.refresh_ui(f"已撤销 {card}")

    def remove_selected(self):
        item = self.card_list.currentItem()
        if item is None:
            self.refresh_ui("请先选择一张已收集的卡牌")
            return

        card = item.data(Qt.ItemDataRole.UserRole)
        if self.record.remove_card(card):
            self.refresh_ui(f"已删除 {card}")
        else:
            self.refresh_ui(f"{card} 不存在")

    def clear_all(self):
        if self.record.count() == 0:
            self.refresh_ui("当前没有需要清空的收集记录")
            return

        reply = QMessageBox.question(
            self,
            APP_NAME,
            "确认清空全部收集记录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            self.refresh_ui("已取消清空操作")
            return

        self.record.clear()
        self.refresh_ui("已清空全部收集记录")

    def refresh_ui(self, status_text=None):
        current_suit = self.record.get_current_suit()
        collected_count = self.record.count()
        missing_count = self.record.remaining_count()
        last_card = self.record.last_card() or "无"
        recorded_ranks = self.record.recorded_ranks(current_suit)
        missing_ranks = [rank for rank in RANKS if rank not in recorded_ranks]

        self.summary_label.setText(
            f"已收集：{collected_count}/{TOTAL_CARDS}    未收集：{missing_count}\n"
            f"当前录入花色：{current_suit}    最近标记：{last_card}"
        )
        self.detail_label.setText(
            f"{current_suit} 花色已收集：{'、'.join(recorded_ranks) if recorded_ranks else '无'}\n"
            f"{current_suit} 花色待收集：{'、'.join(missing_ranks) if missing_ranks else '无'}"
        )

        self._update_quick_input_buttons(
            self.suit_buttons,
            self.rank_buttons,
            self.joker_buttons,
        )

        for card, button in self.overview_buttons.items():
            self._set_button_color(button, self.record.exists(card), compact=True)

        self.card_list.clear()
        for index, card in enumerate(self.record.all_cards(), start=1):
            item = QListWidgetItem(f"{index:>2}. {card}")
            item.setData(Qt.ItemDataRole.UserRole, card)
            self.card_list.addItem(item)

        self._sync_window_buttons()

        if self.mini_window is not None:
            self.mini_window.refresh_ui()


    def closeEvent(self, event):
        if self.mini_window is not None:
            self.mini_window.close()
        super().closeEvent(event)

    def run(self):
        self.show()
