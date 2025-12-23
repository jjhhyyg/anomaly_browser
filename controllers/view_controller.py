"""视图控制器"""
from pathlib import Path
from typing import Optional, List
import numpy as np
from PySide6.QtWidgets import QFileDialog, QMessageBox
from PySide6.QtCore import QObject

from models.dataset_info import SplitType
from models.sample import Sample, BoundingBox
from services.dataset_manager import DatasetManager
from services.image_loader import ImageLoader
from services.mask_processor import MaskProcessor
from services.stats_service import StatsService
from services.export_service import ExportService
from views.main_window import MainWindow
from views.stats_dialog import StatsDialog
from config import DEFAULT_DATA_ROOT


class ViewController(QObject):
    """视图控制器

    连接 UI 和数据层，管理应用程序状态。
    """

    def __init__(self, window: MainWindow, data_root: Optional[Path] = None):
        super().__init__()
        self.window = window
        self.data_root = data_root or DEFAULT_DATA_ROOT

        # 初始化服务
        self.dataset_manager = DatasetManager(self.data_root)
        self.image_loader = ImageLoader()
        self.mask_processor = MaskProcessor()
        self.stats_service = StatsService(self.dataset_manager)
        self.export_service = ExportService(self.image_loader, self.mask_processor)

        # 当前状态
        self._samples: List[Sample] = []
        self._current_sample: Optional[Sample] = None

        # 连接信号
        self._connect_signals()

        # 初始加载
        self._load_datasets()

    def _connect_signals(self):
        """连接所有信号"""
        panel = self.window.control_panel

        # 控制面板信号
        panel.dataset_changed.connect(self._on_dataset_changed)
        panel.product_changed.connect(self._on_product_changed)
        panel.split_changed.connect(self._on_split_changed)
        panel.defect_type_changed.connect(self._on_defect_type_changed)
        panel.display_mode_changed.connect(self._on_display_mode_changed)
        panel.show_mask_changed.connect(self._on_display_option_changed)
        panel.show_bbox_changed.connect(self._on_display_option_changed)
        panel.mask_color_changed.connect(self._on_display_option_changed)
        panel.mask_opacity_changed.connect(self._on_display_option_changed)

        # 缩略图导航
        self.window.thumbnail_strip.sample_selected.connect(self._on_sample_selected)

        # 菜单动作
        self.window.open_action.triggered.connect(self._on_open_directory)
        self.window.export_action.triggered.connect(self._on_export)
        self.window.stats_action.triggered.connect(self._on_show_stats)
        self.window.fit_action.triggered.connect(self._on_fit_view)
        self.window.zoom_in_action.triggered.connect(self._on_zoom_in)
        self.window.zoom_out_action.triggered.connect(self._on_zoom_out)

    def _load_datasets(self):
        """加载数据集列表"""
        datasets = self.dataset_manager.discover_datasets()
        dataset_names = [d.name for d in datasets]
        self.window.control_panel.set_datasets(dataset_names)

        if datasets:
            self._on_dataset_changed(dataset_names[0])

    def _on_dataset_changed(self, dataset_name: str):
        """数据集改变"""
        products = self.dataset_manager.get_products(dataset_name)
        self.window.control_panel.set_products(products)

        if products:
            self._on_product_changed(products[0])

    def _on_product_changed(self, product_name: str):
        """产品改变"""
        dataset_name = self.window.control_panel.current_dataset
        splits = self.dataset_manager.get_splits(dataset_name, product_name)

        # 更新 split 选项状态
        train_enabled = SplitType.TRAIN in splits
        test_enabled = SplitType.TEST in splits
        self.window.control_panel.set_splits_enabled(train_enabled, test_enabled)

        # 加载缺陷类型
        self._load_defect_types()

    def _on_split_changed(self, split: str):
        """Split 改变"""
        self._load_defect_types()

    def _load_defect_types(self):
        """加载缺陷类型列表"""
        panel = self.window.control_panel
        dataset_name = panel.current_dataset
        product = panel.current_product
        split_str = panel.current_split

        if not all([dataset_name, product, split_str]):
            return

        split = SplitType.TRAIN if split_str == "train" else SplitType.TEST
        defect_types = self.dataset_manager.get_defect_types(
            dataset_name, product, split
        )
        panel.set_defect_types(defect_types)

        if defect_types:
            self._on_defect_type_changed(defect_types[0])

    def _on_defect_type_changed(self, defect_type: str):
        """缺陷类型改变"""
        self._load_samples()

    def _load_samples(self):
        """加载样本列表"""
        panel = self.window.control_panel
        dataset_name = panel.current_dataset
        product = panel.current_product
        split_str = panel.current_split
        defect_type = panel.current_defect_type

        if not all([dataset_name, product, split_str, defect_type]):
            return

        split = SplitType.TRAIN if split_str == "train" else SplitType.TEST
        self._samples = self.dataset_manager.get_samples(
            dataset_name, product, split, defect_type
        )

        # 更新缩略图
        self.window.thumbnail_strip.set_samples(self._samples)

        # 显示第一个样本
        if self._samples:
            self._on_sample_selected(0)
        else:
            self._clear_display()
            self.window.update_status("No samples found")

    def _on_sample_selected(self, index: int):
        """样本选择改变"""
        if 0 <= index < len(self._samples):
            self._current_sample = self._samples[index]
            self._update_display()

    def _on_display_mode_changed(self, mode: str):
        """显示模式改变"""
        self.window.set_display_mode(mode)
        self._update_display()

    def _on_display_option_changed(self, *args):
        """显示选项改变"""
        self._update_display()

    def _update_display(self):
        """更新图像显示"""
        if self._current_sample is None:
            self._clear_display()
            return

        sample = self._current_sample
        panel = self.window.control_panel

        # 加载图像
        image = self.image_loader.load_image(sample.image_path)
        if image is None:
            self.window.update_status(f"Failed to load image: {sample.image_path}")
            return

        # 加载掩码（如果有）
        mask = None
        bboxes = []
        if sample.has_mask:
            mask = self.image_loader.load_mask(sample.mask_path)
            if mask is not None:
                # 确保掩码与图像大小一致
                mask = self.mask_processor.resize_mask_to_image(mask, image)
                bboxes = self.mask_processor.compute_bboxes(mask)

        # 根据显示模式更新
        if panel.display_mode == "overlay":
            self._update_overlay_display(image, mask, bboxes)
        else:
            self._update_sidebyside_display(image, mask, bboxes)

        # 更新状态栏
        h, w = image.shape[:2]
        status = f"{sample.image_path.name} | {w}x{h}"
        if bboxes:
            status += f" | {len(bboxes)} defect region(s)"
        self.window.update_status(status)

    def _update_overlay_display(self, image: np.ndarray,
                                mask: Optional[np.ndarray],
                                bboxes: List[BoundingBox]):
        """更新重叠模式显示"""
        panel = self.window.control_panel
        result = image.copy()

        # 叠加掩码
        if mask is not None and panel.show_mask:
            result = self.mask_processor.create_overlay(
                result, mask, panel.mask_color, panel.mask_opacity
            )

        # 绘制边界框
        if bboxes and panel.show_bbox:
            result = self.mask_processor.draw_bboxes(result, bboxes)

        self.window.overlay_viewer.set_image(result)

    def _update_sidebyside_display(self, image: np.ndarray,
                                   mask: Optional[np.ndarray],
                                   bboxes: List[BoundingBox]):
        """更新并排模式显示"""
        panel = self.window.control_panel

        # 原图
        original = image.copy()

        # 掩码显示
        if mask is not None:
            mask_display = self.mask_processor.create_mask_display(mask)
        else:
            mask_display = np.zeros_like(image)

        # 带 bbox 的图像
        bbox_image = image.copy()
        if bboxes:
            bbox_image = self.mask_processor.draw_bboxes(bbox_image, bboxes)

        self.window.sidebyside_viewer.set_images(original, mask_display, bbox_image)

    def _clear_display(self):
        """清除显示"""
        self.window.overlay_viewer.clear()
        self.window.sidebyside_viewer.clear()

    def _on_open_directory(self):
        """打开目录"""
        directory = QFileDialog.getExistingDirectory(
            self.window, "Select Dataset Directory", str(self.data_root)
        )
        if directory:
            self.data_root = Path(directory)
            self.dataset_manager = DatasetManager(self.data_root)
            self.stats_service = StatsService(self.dataset_manager)
            self._load_datasets()

    def _on_export(self):
        """导出当前视图"""
        if self._current_sample is None:
            QMessageBox.warning(self.window, "Export", "No sample selected.")
            return

        # 选择保存路径
        default_name = f"{self._current_sample.sample_id}_export.png"
        path, _ = QFileDialog.getSaveFileName(
            self.window, "Export Image", default_name,
            "PNG Files (*.png);;All Files (*)"
        )
        if not path:
            return

        path = Path(path)
        panel = self.window.control_panel

        # 根据模式导出
        if panel.display_mode == "overlay":
            success = self.export_service.export_overlay(
                self._current_sample, path,
                panel.mask_color, panel.mask_opacity,
                panel.show_bbox
            )
        else:
            success = self.export_service.export_sidebyside(
                self._current_sample, path
            )

        if success:
            QMessageBox.information(
                self.window, "Export", f"Image exported to:\n{path}"
            )
        else:
            QMessageBox.warning(self.window, "Export", "Failed to export image.")

    def _on_show_stats(self):
        """显示统计信息"""
        dialog = StatsDialog(self.stats_service, self.window)
        dialog.exec()

    def _on_fit_view(self):
        """适应窗口"""
        if self.window.control_panel.display_mode == "overlay":
            self.window.overlay_viewer.fit_in_view()
        else:
            self.window.sidebyside_viewer.fit_all()

    def _on_zoom_in(self):
        """放大"""
        if self.window.control_panel.display_mode == "overlay":
            self.window.overlay_viewer.zoom_in()

    def _on_zoom_out(self):
        """缩小"""
        if self.window.control_panel.display_mode == "overlay":
            self.window.overlay_viewer.zoom_out()
