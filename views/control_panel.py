"""控制面板组件"""
from typing import Optional, List
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QRadioButton,
    QButtonGroup, QCheckBox, QSlider, QPushButton, QLabel,
    QColorDialog, QGroupBox, QSpacerItem, QSizePolicy, QListView
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QColor

from utils.qt_utils import create_separator, create_header_label
from config import DEFAULT_MASK_COLOR, DEFAULT_MASK_OPACITY


class ControlPanel(QWidget):
    """控制面板

    包含数据集选择、显示模式切换、显示选项等控件。
    """

    # 信号定义
    dataset_changed = Signal(str)
    product_changed = Signal(str)
    split_changed = Signal(str)
    defect_type_changed = Signal(str)
    display_mode_changed = Signal(str)  # 'overlay' or 'sidebyside'
    show_mask_changed = Signal(bool)
    show_bbox_changed = Signal(bool)
    mask_color_changed = Signal(tuple)  # (R, G, B)
    mask_opacity_changed = Signal(float)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        # 当前状态（必须在 _setup_ui 之前初始化）
        self._mask_color = DEFAULT_MASK_COLOR
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        """设置 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # === 数据选择部分 ===
        data_group = QGroupBox("Data Selection")
        data_layout = QVBoxLayout(data_group)

        # 数据集选择
        data_layout.addWidget(QLabel("Dataset:"))
        self.dataset_combo = QComboBox()
        self.dataset_combo.setView(QListView())
        self.dataset_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        data_layout.addWidget(self.dataset_combo)

        # 产品选择
        data_layout.addWidget(QLabel("Product:"))
        self.product_combo = QComboBox()
        self.product_combo.setView(QListView(self.product_combo))
        self.product_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        data_layout.addWidget(self.product_combo)

        # Split 选择
        split_layout = QHBoxLayout()
        self.split_group = QButtonGroup(self)
        self.train_radio = QRadioButton("Train")
        self.test_radio = QRadioButton("Test")
        self.test_radio.setChecked(True)
        self.split_group.addButton(self.train_radio, 0)
        self.split_group.addButton(self.test_radio, 1)
        split_layout.addWidget(QLabel("Split:"))
        split_layout.addWidget(self.train_radio)
        split_layout.addWidget(self.test_radio)
        split_layout.addStretch()
        data_layout.addLayout(split_layout)

        # 缺陷类型选择
        data_layout.addWidget(QLabel("Defect Type:"))
        self.defect_combo = QComboBox()
        self.defect_combo.setView(QListView(self.defect_combo))
        self.defect_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        data_layout.addWidget(self.defect_combo)

        layout.addWidget(data_group)

        # === 显示模式部分 ===
        mode_group = QGroupBox("Display Mode")
        mode_layout = QVBoxLayout(mode_group)

        self.mode_group = QButtonGroup(self)
        self.overlay_radio = QRadioButton("Overlay")
        self.sidebyside_radio = QRadioButton("Side by Side")
        self.overlay_radio.setChecked(True)
        self.mode_group.addButton(self.overlay_radio, 0)
        self.mode_group.addButton(self.sidebyside_radio, 1)
        mode_layout.addWidget(self.overlay_radio)
        mode_layout.addWidget(self.sidebyside_radio)

        layout.addWidget(mode_group)

        # === 显示选项部分 ===
        options_group = QGroupBox("Display Options")
        options_layout = QVBoxLayout(options_group)

        self.show_mask_check = QCheckBox("Show Mask")
        self.show_mask_check.setChecked(True)
        options_layout.addWidget(self.show_mask_check)

        self.show_bbox_check = QCheckBox("Show Bounding Box")
        self.show_bbox_check.setChecked(True)
        options_layout.addWidget(self.show_bbox_check)

        # 掩码颜色
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Mask Color:"))
        self.color_button = QPushButton()
        self.color_button.setFixedSize(30, 30)
        self._update_color_button()
        color_layout.addWidget(self.color_button)
        color_layout.addStretch()
        options_layout.addLayout(color_layout)

        # 透明度
        opacity_layout = QVBoxLayout()
        opacity_label_layout = QHBoxLayout()
        opacity_label_layout.addWidget(QLabel("Opacity:"))
        self.opacity_value_label = QLabel(f"{DEFAULT_MASK_OPACITY:.1f}")
        opacity_label_layout.addWidget(self.opacity_value_label)
        opacity_label_layout.addStretch()
        opacity_layout.addLayout(opacity_label_layout)

        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setValue(int(DEFAULT_MASK_OPACITY * 100))
        opacity_layout.addWidget(self.opacity_slider)
        options_layout.addLayout(opacity_layout)

        layout.addWidget(options_group)

        # 弹簧
        layout.addStretch()

        # 固定宽度
        self.setFixedWidth(220)

    def _connect_signals(self):
        """连接信号"""
        self.dataset_combo.currentTextChanged.connect(self._on_dataset_changed)
        self.product_combo.currentTextChanged.connect(self._on_product_changed)
        self.split_group.buttonClicked.connect(self._on_split_changed)
        self.defect_combo.currentTextChanged.connect(self._on_defect_changed)
        self.mode_group.buttonClicked.connect(self._on_mode_changed)
        self.show_mask_check.toggled.connect(self.show_mask_changed)
        self.show_bbox_check.toggled.connect(self.show_bbox_changed)
        self.color_button.clicked.connect(self._on_color_clicked)
        self.opacity_slider.valueChanged.connect(self._on_opacity_changed)

    def _on_dataset_changed(self, text: str):
        if text:
            self.dataset_changed.emit(text)

    def _on_product_changed(self, text: str):
        if text:
            self.product_changed.emit(text)

    def _on_split_changed(self):
        split = "train" if self.train_radio.isChecked() else "test"
        self.split_changed.emit(split)

    def _on_defect_changed(self, text: str):
        if text:
            self.defect_type_changed.emit(text)

    def _on_mode_changed(self):
        mode = "overlay" if self.overlay_radio.isChecked() else "sidebyside"
        self.display_mode_changed.emit(mode)

    def _on_color_clicked(self):
        color = QColorDialog.getColor(
            QColor(*self._mask_color), self, "Select Mask Color"
        )
        if color.isValid():
            self._mask_color = (color.red(), color.green(), color.blue())
            self._update_color_button()
            self.mask_color_changed.emit(self._mask_color)

    def _on_opacity_changed(self, value: int):
        opacity = value / 100.0
        self.opacity_value_label.setText(f"{opacity:.1f}")
        self.mask_opacity_changed.emit(opacity)

    def _update_color_button(self):
        """更新颜色按钮的背景色"""
        r, g, b = self._mask_color
        self.color_button.setStyleSheet(
            f"background-color: rgb({r}, {g}, {b}); border: 1px solid #888;"
        )

    # === 公开方法 ===

    def set_datasets(self, datasets: List[str]):
        """设置数据集列表"""
        self.dataset_combo.blockSignals(True)
        self.dataset_combo.clear()
        self.dataset_combo.addItems(datasets)
        self.dataset_combo.blockSignals(False)

    def set_products(self, products: List[str]):
        """设置产品列表"""
        self.product_combo.blockSignals(True)
        self.product_combo.clear()
        self.product_combo.addItems(products)
        self.product_combo.blockSignals(False)

    def set_defect_types(self, defect_types: List[str]):
        """设置缺陷类型列表"""
        self.defect_combo.blockSignals(True)
        self.defect_combo.clear()
        self.defect_combo.addItems(defect_types)
        self.defect_combo.blockSignals(False)

    def set_splits_enabled(self, train_enabled: bool, test_enabled: bool):
        """设置 split 选项的可用状态"""
        self.train_radio.setEnabled(train_enabled)
        self.test_radio.setEnabled(test_enabled)
        if not train_enabled and test_enabled:
            self.test_radio.setChecked(True)
        elif train_enabled and not test_enabled:
            self.train_radio.setChecked(True)

    @property
    def current_dataset(self) -> str:
        return self.dataset_combo.currentText()

    @property
    def current_product(self) -> str:
        return self.product_combo.currentText()

    @property
    def current_split(self) -> str:
        return "train" if self.train_radio.isChecked() else "test"

    @property
    def current_defect_type(self) -> str:
        return self.defect_combo.currentText()

    @property
    def display_mode(self) -> str:
        return "overlay" if self.overlay_radio.isChecked() else "sidebyside"

    @property
    def show_mask(self) -> bool:
        return self.show_mask_check.isChecked()

    @property
    def show_bbox(self) -> bool:
        return self.show_bbox_check.isChecked()

    @property
    def mask_color(self) -> tuple:
        return self._mask_color

    @property
    def mask_opacity(self) -> float:
        return self.opacity_slider.value() / 100.0
