"""导出服务"""
from pathlib import Path
from typing import Optional, Tuple, List
import numpy as np
import cv2

from models.sample import Sample, BoundingBox
from .image_loader import ImageLoader
from .mask_processor import MaskProcessor
from config import DEFAULT_MASK_COLOR, DEFAULT_MASK_OPACITY, DEFAULT_BBOX_COLOR


class ExportService:
    """导出服务

    提供图像导出功能。
    """

    def __init__(self, image_loader: ImageLoader,
                 mask_processor: MaskProcessor):
        """
        Args:
            image_loader: 图像加载器
            mask_processor: 掩码处理器
        """
        self.image_loader = image_loader
        self.mask_processor = mask_processor

    def export_original(self, sample: Sample,
                        output_path: Path) -> bool:
        """导出原始图像

        Args:
            sample: 样本对象
            output_path: 输出路径

        Returns:
            是否成功
        """
        image = self.image_loader.load_image(sample.image_path)
        if image is None:
            return False
        return self._save_image(image, output_path)

    def export_mask(self, sample: Sample,
                    output_path: Path) -> bool:
        """导出掩码图像（黑白）

        Args:
            sample: 样本对象
            output_path: 输出路径

        Returns:
            是否成功
        """
        if not sample.has_mask:
            return False

        mask = self.image_loader.load_mask(sample.mask_path)
        if mask is None:
            return False

        return self._save_image(mask, output_path, is_grayscale=True)

    def export_overlay(self, sample: Sample,
                       output_path: Path,
                       mask_color: Tuple[int, int, int] = DEFAULT_MASK_COLOR,
                       mask_opacity: float = DEFAULT_MASK_OPACITY,
                       show_bbox: bool = True,
                       bbox_color: Tuple[int, int, int] = DEFAULT_BBOX_COLOR
                       ) -> bool:
        """导出带掩码叠加的图像

        Args:
            sample: 样本对象
            output_path: 输出路径
            mask_color: 掩码颜色
            mask_opacity: 掩码透明度
            show_bbox: 是否显示边界框
            bbox_color: 边界框颜色

        Returns:
            是否成功
        """
        image = self.image_loader.load_image(sample.image_path)
        if image is None:
            return False

        result = image.copy()

        if sample.has_mask:
            mask = self.image_loader.load_mask(sample.mask_path)
            if mask is not None:
                # 调整掩码大小
                mask = self.mask_processor.resize_mask_to_image(mask, image)
                # 创建叠加
                result = self.mask_processor.create_overlay(
                    result, mask, mask_color, mask_opacity
                )
                # 绘制边界框
                if show_bbox:
                    bboxes = self.mask_processor.compute_bboxes(mask)
                    result = self.mask_processor.draw_bboxes(
                        result, bboxes, bbox_color
                    )

        return self._save_image(result, output_path)

    def export_sidebyside(self, sample: Sample,
                          output_path: Path,
                          bbox_color: Tuple[int, int, int] = DEFAULT_BBOX_COLOR
                          ) -> bool:
        """导出并排展示的图像（原图 | 掩码 | 原图+bbox）

        Args:
            sample: 样本对象
            output_path: 输出路径
            bbox_color: 边界框颜色

        Returns:
            是否成功
        """
        image = self.image_loader.load_image(sample.image_path)
        if image is None:
            return False

        h, w = image.shape[:2]

        # 准备三张图
        original = image.copy()

        if sample.has_mask:
            mask = self.image_loader.load_mask(sample.mask_path)
            if mask is not None:
                mask = self.mask_processor.resize_mask_to_image(mask, image)
                mask_display = self.mask_processor.create_mask_display(mask)
                bboxes = self.mask_processor.compute_bboxes(mask)
                bbox_image = self.mask_processor.draw_bboxes(
                    image, bboxes, bbox_color
                )
            else:
                mask_display = np.zeros_like(image)
                bbox_image = image.copy()
        else:
            mask_display = np.zeros_like(image)
            bbox_image = image.copy()

        # 水平拼接
        result = np.hstack([original, mask_display, bbox_image])

        return self._save_image(result, output_path)

    def _save_image(self, image: np.ndarray, path: Path,
                    is_grayscale: bool = False) -> bool:
        """保存图像到文件

        Args:
            image: 图像数组
            path: 输出路径
            is_grayscale: 是否为灰度图

        Returns:
            是否成功
        """
        try:
            # 确保目录存在
            path.parent.mkdir(parents=True, exist_ok=True)

            if is_grayscale:
                cv2.imwrite(str(path), image)
            else:
                # RGB to BGR
                image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
                cv2.imwrite(str(path), image_bgr)
            return True
        except Exception:
            return False
