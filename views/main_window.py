"""主窗口"""
from pathlib import Path
from typing import Optional
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QStackedWidget, QStatusBar, QMenuBar, QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QAction, QKeySequence

from config import DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT
from .control_panel import ControlPanel
from .image_viewer import ImageViewer
from .sidebyside_viewer import SideBySideViewer
from .thumbnail_strip import ThumbnailStrip


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._setup_menu()
        self._setup_statusbar()

    def _setup_ui(self):
        """设置 UI"""
        self.setWindowTitle("Anomaly Dataset Browser")
        self.resize(DEFAULT_WINDOW_WIDTH, DEFAULT_WINDOW_HEIGHT)

        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)

        # 左侧控制面板
        self.control_panel = ControlPanel()
        main_layout.addWidget(self.control_panel)

        # 右侧内容区
        right_layout = QVBoxLayout()
        right_layout.setSpacing(5)

        # 图像展示区（使用堆叠部件切换模式）
        self.display_stack = QStackedWidget()

        # 重叠模式查看器
        self.overlay_viewer = ImageViewer()
        self.display_stack.addWidget(self.overlay_viewer)

        # 并排模式查看器
        self.sidebyside_viewer = SideBySideViewer()
        self.display_stack.addWidget(self.sidebyside_viewer)

        right_layout.addWidget(self.display_stack, stretch=1)

        # 底部缩略图导航
        self.thumbnail_strip = ThumbnailStrip()
        right_layout.addWidget(self.thumbnail_strip)

        main_layout.addLayout(right_layout, stretch=1)

    def _setup_menu(self):
        """设置菜单栏"""
        menubar = self.menuBar()

        # File 菜单
        file_menu = menubar.addMenu("File")

        self.open_action = QAction("Open Directory...", self)
        self.open_action.setShortcut(QKeySequence.StandardKey.Open)
        file_menu.addAction(self.open_action)

        file_menu.addSeparator()

        self.export_action = QAction("Export Current View...", self)
        self.export_action.setShortcut("Ctrl+E")
        file_menu.addAction(self.export_action)

        file_menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View 菜单
        view_menu = menubar.addMenu("View")

        self.stats_action = QAction("Statistics...", self)
        self.stats_action.setShortcut("Ctrl+I")
        view_menu.addAction(self.stats_action)

        view_menu.addSeparator()

        self.fit_action = QAction("Fit to Window", self)
        self.fit_action.setShortcut("Ctrl+0")
        view_menu.addAction(self.fit_action)

        self.zoom_in_action = QAction("Zoom In", self)
        self.zoom_in_action.setShortcut(QKeySequence.StandardKey.ZoomIn)
        view_menu.addAction(self.zoom_in_action)

        self.zoom_out_action = QAction("Zoom Out", self)
        self.zoom_out_action.setShortcut(QKeySequence.StandardKey.ZoomOut)
        view_menu.addAction(self.zoom_out_action)

        # Help 菜单
        help_menu = menubar.addMenu("Help")

        about_action = QAction("About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_statusbar(self):
        """设置状态栏"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        self.statusbar.showMessage("Ready")

    def _show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            self,
            "About Anomaly Dataset Browser",
            "Anomaly Dataset Browser\n\n"
            "A tool for browsing industrial anomaly detection datasets.\n\n"
            "Supported datasets:\n"
            "- MVTec_AD\n"
            "- Visa\n"
            "- mvtec_loco\n"
            "- MPDD\n"
            "- WFDD"
        )

    def set_display_mode(self, mode: str):
        """设置显示模式

        Args:
            mode: 'overlay' 或 'sidebyside'
        """
        if mode == "overlay":
            self.display_stack.setCurrentWidget(self.overlay_viewer)
        else:
            self.display_stack.setCurrentWidget(self.sidebyside_viewer)

    def update_status(self, message: str):
        """更新状态栏消息"""
        self.statusbar.showMessage(message)

    def keyPressEvent(self, event):
        """键盘事件"""
        key = event.key()

        # 左右箭头导航
        if key == Qt.Key.Key_Left:
            idx = self.thumbnail_strip.current_index
            if idx > 0:
                self.thumbnail_strip.set_current_index(idx - 1)
                self.thumbnail_strip.sample_selected.emit(idx - 1)
        elif key == Qt.Key.Key_Right:
            idx = self.thumbnail_strip.current_index
            samples_count = len(self.thumbnail_strip._samples)
            if idx < samples_count - 1:
                self.thumbnail_strip.set_current_index(idx + 1)
                self.thumbnail_strip.sample_selected.emit(idx + 1)
        else:
            super().keyPressEvent(event)
