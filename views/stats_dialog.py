"""统计视图对话框"""
from typing import Optional
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QComboBox, QLabel, QPushButton, QHeaderView, QTabWidget, QWidget, QListView
)
from PySide6.QtCore import Qt

from services.stats_service import StatsService, DatasetStats, ProductStats


class StatsDialog(QDialog):
    """统计视图对话框

    显示数据集的样本数量统计信息。
    """

    def __init__(self, stats_service: StatsService, parent=None):
        super().__init__(parent)
        self.stats_service = stats_service
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        """设置 UI"""
        self.setWindowTitle("Dataset Statistics")
        self.setMinimumSize(700, 500)

        layout = QVBoxLayout(self)

        # 数据集选择
        selector_layout = QHBoxLayout()
        selector_layout.addWidget(QLabel("Dataset:"))
        self.dataset_combo = QComboBox()
        self.dataset_combo.setView(QListView(self.dataset_combo))
        self.dataset_combo.setMinimumWidth(150)
        self.dataset_combo.currentTextChanged.connect(self._on_dataset_changed)
        selector_layout.addWidget(self.dataset_combo)
        selector_layout.addStretch()
        layout.addLayout(selector_layout)

        # 标签页
        self.tab_widget = QTabWidget()

        # 概览标签页
        overview_widget = QWidget()
        overview_layout = QVBoxLayout(overview_widget)

        self.overview_table = QTableWidget()
        self.overview_table.setColumnCount(2)
        self.overview_table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.overview_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        overview_layout.addWidget(self.overview_table)
        self.tab_widget.addTab(overview_widget, "Overview")

        # 产品详情标签页
        products_widget = QWidget()
        products_layout = QVBoxLayout(products_widget)

        self.products_table = QTableWidget()
        self.products_table.setColumnCount(5)
        self.products_table.setHorizontalHeaderLabels([
            "Product", "Train (good)", "Test (good)", "Test (defect)", "Defect Types"
        ])
        self.products_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        products_layout.addWidget(self.products_table)
        self.tab_widget.addTab(products_widget, "Products")

        # 缺陷类型标签页
        defects_widget = QWidget()
        defects_layout = QVBoxLayout(defects_widget)

        defect_selector_layout = QHBoxLayout()
        defect_selector_layout.addWidget(QLabel("Product:"))
        self.product_combo = QComboBox()
        self.product_combo.setView(QListView(self.product_combo))
        self.product_combo.setMinimumWidth(150)
        self.product_combo.currentTextChanged.connect(self._on_product_changed)
        defect_selector_layout.addWidget(self.product_combo)
        defect_selector_layout.addStretch()
        defects_layout.addLayout(defect_selector_layout)

        self.defects_table = QTableWidget()
        self.defects_table.setColumnCount(2)
        self.defects_table.setHorizontalHeaderLabels(["Defect Type", "Count"])
        self.defects_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        defects_layout.addWidget(self.defects_table)
        self.tab_widget.addTab(defects_widget, "Defect Types")

        layout.addWidget(self.tab_widget)

        # 关闭按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)
        button_layout.addWidget(close_button)
        layout.addLayout(button_layout)

    def _load_data(self):
        """加载数据"""
        # 填充数据集列表
        dataset_names = self.stats_service.dataset_manager.dataset_names
        self.dataset_combo.addItems(dataset_names)

        if dataset_names:
            self._on_dataset_changed(dataset_names[0])

    def _on_dataset_changed(self, dataset_name: str):
        """数据集改变"""
        if not dataset_name:
            return

        stats = self.stats_service.get_dataset_stats(dataset_name)
        self._update_overview(stats)
        self._update_products(stats)

        # 更新产品选择器
        self.product_combo.blockSignals(True)
        self.product_combo.clear()
        self.product_combo.addItems(list(stats.product_stats.keys()))
        self.product_combo.blockSignals(False)

        if stats.product_stats:
            first_product = list(stats.product_stats.keys())[0]
            self._on_product_changed(first_product)

    def _on_product_changed(self, product_name: str):
        """产品改变"""
        if not product_name:
            return

        dataset_name = self.dataset_combo.currentText()
        if not dataset_name:
            return

        stats = self.stats_service.get_dataset_stats(dataset_name)
        product_stats = stats.product_stats.get(product_name)
        if product_stats:
            self._update_defects(product_stats)

    def _update_overview(self, stats: DatasetStats):
        """更新概览表"""
        metrics = [
            ("Dataset", stats.dataset_name),
            ("Total Products", str(stats.total_products)),
            ("Total Samples", str(stats.total_samples)),
            ("Training Samples", str(stats.train_samples)),
            ("Testing Samples", str(stats.test_samples)),
            ("Defect Type Count", str(stats.defect_types_count)),
        ]

        self.overview_table.setRowCount(len(metrics))
        for row, (metric, value) in enumerate(metrics):
            self.overview_table.setItem(row, 0, QTableWidgetItem(metric))
            self.overview_table.setItem(row, 1, QTableWidgetItem(value))

    def _update_products(self, stats: DatasetStats):
        """更新产品表"""
        products = list(stats.product_stats.values())
        self.products_table.setRowCount(len(products))

        for row, pstats in enumerate(products):
            self.products_table.setItem(
                row, 0, QTableWidgetItem(pstats.product_name)
            )
            self.products_table.setItem(
                row, 1, QTableWidgetItem(str(pstats.train_good))
            )
            self.products_table.setItem(
                row, 2, QTableWidgetItem(str(pstats.test_good))
            )
            self.products_table.setItem(
                row, 3, QTableWidgetItem(str(pstats.test_defect))
            )
            self.products_table.setItem(
                row, 4, QTableWidgetItem(str(len(pstats.defect_types)))
            )

    def _update_defects(self, pstats: ProductStats):
        """更新缺陷类型表"""
        defects = list(pstats.defect_types.items())
        self.defects_table.setRowCount(len(defects))

        for row, (dtype, count) in enumerate(defects):
            self.defects_table.setItem(row, 0, QTableWidgetItem(dtype))
            self.defects_table.setItem(row, 1, QTableWidgetItem(str(count)))
