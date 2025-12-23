"""缩略图导航条"""
from typing import List, Optional
from pathlib import Path
import numpy as np
import cv2
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QSizePolicy
)
from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtGui import QIcon, QPixmap

from models.sample import Sample
from utils.image_utils import numpy_to_qpixmap
from config import THUMBNAIL_SIZE


class ThumbnailStrip(QWidget):
    """缩略图导航条

    显示当前样本列表的缩略图，支持点击导航。
    """

    # 信号
    sample_selected = Signal(int)  # 选中的样本索引

    def __init__(self, parent=None):
        super().__init__(parent)
        self._samples: List[Sample] = []
        self._current_index = 0
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        """设置 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # 导航栏
        nav_layout = QHBoxLayout()

        # 左侧：快捷键说明
        self.shortcut_label = QLabel("← → : Switch")
        self.shortcut_label.setStyleSheet("color: #888; font-size: 11px;")
        nav_layout.addWidget(self.shortcut_label)

        nav_layout.addStretch()

        # 中间：导航按钮和计数
        self.prev_button = QPushButton("◀")
        self.prev_button.setFixedWidth(36)
        nav_layout.addWidget(self.prev_button)

        self.index_label = QLabel("0 / 0")
        self.index_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.index_label.setMinimumWidth(80)
        nav_layout.addWidget(self.index_label)

        self.next_button = QPushButton("▶")
        self.next_button.setFixedWidth(36)
        nav_layout.addWidget(self.next_button)

        nav_layout.addStretch()

        # 右侧：文件名标签
        self.filename_label = QLabel("")
        self.filename_label.setStyleSheet("color: #666;")
        self.filename_label.setMinimumWidth(150)
        self.filename_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        nav_layout.addWidget(self.filename_label)

        layout.addLayout(nav_layout)

        # 缩略图列表 - 增加高度以容纳文字
        self.list_widget = QListWidget()
        self.list_widget.setFlow(QListWidget.Flow.LeftToRight)
        self.list_widget.setWrapping(False)
        self.list_widget.setViewMode(QListWidget.ViewMode.IconMode)
        self.list_widget.setIconSize(QSize(*THUMBNAIL_SIZE))
        self.list_widget.setSpacing(5)
        # 高度 = 图标高度 + 文字高度 + 间距 + 滚动条
        self.list_widget.setFixedHeight(THUMBNAIL_SIZE[1] + 45)
        self.list_widget.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOn
        )
        self.list_widget.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        layout.addWidget(self.list_widget)

    def _connect_signals(self):
        """连接信号"""
        self.prev_button.clicked.connect(self._on_prev)
        self.next_button.clicked.connect(self._on_next)
        self.list_widget.currentRowChanged.connect(self._on_row_changed)

    def _on_prev(self):
        """上一个"""
        if self._current_index > 0:
            self.set_current_index(self._current_index - 1)
            self.sample_selected.emit(self._current_index)

    def _on_next(self):
        """下一个"""
        if self._current_index < len(self._samples) - 1:
            self.set_current_index(self._current_index + 1)
            self.sample_selected.emit(self._current_index)

    def _on_row_changed(self, row: int):
        """列表选择改变"""
        if row >= 0 and row != self._current_index:
            self._current_index = row
            self._update_nav_label()
            self.sample_selected.emit(row)

    def set_samples(self, samples: List[Sample]):
        """设置样本列表

        Args:
            samples: 样本列表
        """
        self._samples = samples
        self._current_index = 0

        self.list_widget.clear()

        for sample in samples:
            # 创建缩略图
            thumbnail = self._create_thumbnail(sample.image_path)
            item = QListWidgetItem()
            if thumbnail:
                item.setIcon(QIcon(thumbnail))
            item.setText(sample.sample_id)
            item.setToolTip(sample.image_path.name)
            self.list_widget.addItem(item)

        self._update_nav_label()

        if samples:
            self.list_widget.setCurrentRow(0)

    def _create_thumbnail(self, image_path: Path) -> Optional[QPixmap]:
        """创建缩略图"""
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                return None

            # BGR to RGB
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            # 缩放
            h, w = img.shape[:2]
            th, tw = THUMBNAIL_SIZE
            scale = min(tw / w, th / h)
            new_w, new_h = int(w * scale), int(h * scale)
            img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

            return numpy_to_qpixmap(img)
        except Exception:
            return None

    def set_current_index(self, index: int):
        """设置当前索引"""
        if 0 <= index < len(self._samples):
            self._current_index = index
            self.list_widget.blockSignals(True)
            self.list_widget.setCurrentRow(index)
            self.list_widget.blockSignals(False)
            self._update_nav_label()

    def _update_nav_label(self):
        """更新导航标签"""
        total = len(self._samples)
        if total > 0:
            self.index_label.setText(f"{self._current_index + 1} / {total}")
            sample = self._samples[self._current_index]
            self.filename_label.setText(sample.image_path.name)
        else:
            self.index_label.setText("0 / 0")
            self.filename_label.setText("")

        # 更新按钮状态
        self.prev_button.setEnabled(self._current_index > 0)
        self.next_button.setEnabled(self._current_index < len(self._samples) - 1)

    @property
    def current_index(self) -> int:
        return self._current_index

    @property
    def current_sample(self) -> Optional[Sample]:
        if 0 <= self._current_index < len(self._samples):
            return self._samples[self._current_index]
        return None
