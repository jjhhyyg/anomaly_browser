"""并排展示查看器"""
from typing import Optional, Tuple
import numpy as np
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QSizePolicy
)
from PySide6.QtCore import Qt

from .image_viewer import ImageViewer


class SideBySideViewer(QWidget):
    """并排展示查看器

    同时显示三张图：原图、掩码（黑白）、原图+bbox
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        """设置 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        # 图像区域
        viewers_layout = QHBoxLayout()
        viewers_layout.setSpacing(10)

        # 三个查看器
        self.original_viewer = ImageViewer()
        self.mask_viewer = ImageViewer()
        self.bbox_viewer = ImageViewer()

        # 设置大小策略
        for viewer in [self.original_viewer, self.mask_viewer, self.bbox_viewer]:
            viewer.setSizePolicy(
                QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
            )

        # 原图
        original_container = QVBoxLayout()
        original_label = QLabel("Original")
        original_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        original_label.setStyleSheet("font-weight: bold; color: #333;")
        original_container.addWidget(original_label)
        original_container.addWidget(self.original_viewer)
        viewers_layout.addLayout(original_container)

        # 掩码
        mask_container = QVBoxLayout()
        mask_label = QLabel("Mask")
        mask_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mask_label.setStyleSheet("font-weight: bold; color: #333;")
        mask_container.addWidget(mask_label)
        mask_container.addWidget(self.mask_viewer)
        viewers_layout.addLayout(mask_container)

        # bbox
        bbox_container = QVBoxLayout()
        bbox_label = QLabel("Detection")
        bbox_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bbox_label.setStyleSheet("font-weight: bold; color: #333;")
        bbox_container.addWidget(bbox_label)
        bbox_container.addWidget(self.bbox_viewer)
        viewers_layout.addLayout(bbox_container)

        layout.addLayout(viewers_layout)

    def set_images(self, original: np.ndarray,
                   mask_display: np.ndarray,
                   bbox_image: np.ndarray):
        """设置三张图像

        Args:
            original: 原始图像 (H, W, 3)
            mask_display: 掩码显示图像 (H, W, 3)，黑白转 RGB
            bbox_image: 带边界框的图像 (H, W, 3)
        """
        self.original_viewer.set_image(original)
        self.mask_viewer.set_image(mask_display)
        self.bbox_viewer.set_image(bbox_image)

    def clear(self):
        """清除所有图像"""
        self.original_viewer.clear()
        self.mask_viewer.clear()
        self.bbox_viewer.clear()

    def fit_all(self):
        """所有视图适应窗口"""
        self.original_viewer.fit_in_view()
        self.mask_viewer.fit_in_view()
        self.bbox_viewer.fit_in_view()
