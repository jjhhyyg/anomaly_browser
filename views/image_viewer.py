"""图像查看器组件（重叠模式）"""
from typing import Optional
import numpy as np
from PySide6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
)
from PySide6.QtCore import Qt, Signal, QRectF
from PySide6.QtGui import QPixmap, QWheelEvent, QMouseEvent

from utils.image_utils import numpy_to_qpixmap


class ImageViewer(QGraphicsView):
    """图像查看器

    基于 QGraphicsView 实现，支持：
    - 鼠标滚轮缩放
    - 鼠标拖拽平移
    - 适应窗口大小
    """

    # 缩放范围
    MIN_SCALE = 0.1
    MAX_SCALE = 10.0

    def __init__(self, parent=None):
        super().__init__(parent)

        # 创建场景
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)

        # 图像项
        self._pixmap_item: Optional[QGraphicsPixmapItem] = None

        # 当前缩放比例
        self._scale = 1.0

        # 设置属性
        self.setRenderHint(self.renderHints().Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(
            QGraphicsView.ViewportAnchor.AnchorUnderMouse
        )
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # 背景色
        self.setStyleSheet("background-color: #f0f0f0;")

    def set_image(self, image: np.ndarray):
        """设置要显示的图像

        Args:
            image: RGB 格式的 NumPy 数组 (H, W, 3)
        """
        if image is None:
            self.clear()
            return

        pixmap = numpy_to_qpixmap(image)
        if pixmap is None:
            return

        self._set_pixmap(pixmap)

    def set_pixmap(self, pixmap: QPixmap):
        """设置要显示的 QPixmap"""
        self._set_pixmap(pixmap)

    def _set_pixmap(self, pixmap: QPixmap):
        """内部设置 pixmap"""
        # 清除旧的
        self._scene.clear()

        # 添加新的
        self._pixmap_item = self._scene.addPixmap(pixmap)
        self._scene.setSceneRect(QRectF(pixmap.rect()))

        # 适应窗口
        self.fit_in_view()

    def clear(self):
        """清除图像"""
        self._scene.clear()
        self._pixmap_item = None

    def fit_in_view(self):
        """缩放图像以适应视图"""
        if self._pixmap_item is None:
            return

        self.fitInView(self._pixmap_item, Qt.AspectRatioMode.KeepAspectRatio)
        self._scale = self.transform().m11()

    def reset_zoom(self):
        """重置为原始大小"""
        self.resetTransform()
        self._scale = 1.0

    def zoom_in(self):
        """放大"""
        self._zoom(1.25)

    def zoom_out(self):
        """缩小"""
        self._zoom(0.8)

    def _zoom(self, factor: float):
        """执行缩放"""
        new_scale = self._scale * factor
        if self.MIN_SCALE <= new_scale <= self.MAX_SCALE:
            self.scale(factor, factor)
            self._scale = new_scale

    def wheelEvent(self, event: QWheelEvent):
        """鼠标滚轮事件 - 缩放"""
        if event.angleDelta().y() > 0:
            self._zoom(1.15)
        else:
            self._zoom(0.87)

    def resizeEvent(self, event):
        """窗口大小改变时自动适应"""
        super().resizeEvent(event)
        if self._pixmap_item is not None:
            # 仅在首次显示或重置后自动适应
            pass

    @property
    def current_scale(self) -> float:
        """获取当前缩放比例"""
        return self._scale
