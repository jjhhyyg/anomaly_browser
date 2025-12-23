"""掩码处理服务"""
from typing import List, Tuple, Optional
import numpy as np
import cv2

from models.sample import BoundingBox
from config import (
    MIN_CONTOUR_AREA,
    DEFAULT_MASK_COLOR,
    DEFAULT_MASK_OPACITY,
    DEFAULT_BBOX_COLOR,
    DEFAULT_BBOX_THICKNESS
)


class MaskProcessor:
    """掩码处理服务

    提供从掩码计算边界框、创建叠加图像等功能。
    """

    @staticmethod
    def compute_bboxes(mask: np.ndarray,
                       min_area: int = MIN_CONTOUR_AREA) -> List[BoundingBox]:
        """从二值掩码计算边界框

        Args:
            mask: 灰度掩码图像 (H, W)，值范围 [0, 255] 或 [0, 1]
            min_area: 最小连通区域面积阈值，小于此值的区域将被忽略

        Returns:
            边界框列表。一个掩码可能包含多个不连通的缺陷区域。
        """
        if mask is None:
            return []

        # 确保是二值图像
        if mask.max() <= 1:
            binary = (mask * 255).astype(np.uint8)
        else:
            _, binary = cv2.threshold(
                mask.astype(np.uint8), 127, 255, cv2.THRESH_BINARY
            )

        # 查找连通区域的外轮廓
        contours, _ = cv2.findContours(
            binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        bboxes = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area >= min_area:
                x, y, w, h = cv2.boundingRect(contour)
                bboxes.append(BoundingBox(x, y, w, h))

        return bboxes

    @staticmethod
    def create_overlay(image: np.ndarray,
                       mask: np.ndarray,
                       color: Tuple[int, int, int] = DEFAULT_MASK_COLOR,
                       alpha: float = DEFAULT_MASK_OPACITY) -> np.ndarray:
        """创建掩码叠加图像

        只在掩码区域进行半透明混合，非掩码区域保持原样。

        Args:
            image: 原始图像 (H, W, 3) RGB 格式
            mask: 灰度掩码 (H, W)，值范围 [0, 255]
            color: 掩码颜色 (R, G, B)
            alpha: 透明度 (0.0 - 1.0)

        Returns:
            叠加后的图像 (H, W, 3) RGB 格式
        """
        if mask is None:
            return image.copy()

        # 归一化掩码到 [0, 1]
        mask_normalized = mask.astype(np.float32) / 255.0
        # 扩展为 3 通道
        mask_3ch = np.stack([mask_normalized] * 3, axis=-1)

        # 创建颜色层
        color_layer = np.zeros_like(image, dtype=np.float32)
        color_layer[:, :] = color

        # Alpha 混合
        # result = image * (1 - mask * alpha) + color * (mask * alpha)
        overlay = image.astype(np.float32)
        weight = mask_3ch * alpha
        overlay = overlay * (1 - weight) + color_layer * weight

        return overlay.astype(np.uint8)

    @staticmethod
    def draw_bboxes(image: np.ndarray,
                    bboxes: List[BoundingBox],
                    color: Tuple[int, int, int] = DEFAULT_BBOX_COLOR,
                    thickness: int = DEFAULT_BBOX_THICKNESS) -> np.ndarray:
        """在图像上绘制边界框

        Args:
            image: 原始图像 (H, W, 3)
            bboxes: 边界框列表
            color: 边框颜色 (R, G, B)
            thickness: 边框线宽

        Returns:
            绘制了边界框的图像
        """
        result = image.copy()
        # OpenCV 使用 BGR，但我们的图像是 RGB，所以需要转换颜色
        # 不过由于我们直接在 RGB 图像上绘制，保持 RGB 顺序
        for bbox in bboxes:
            cv2.rectangle(
                result,
                (bbox.x, bbox.y),
                (bbox.x + bbox.width, bbox.y + bbox.height),
                color,
                thickness
            )
        return result

    @staticmethod
    def create_mask_display(mask: np.ndarray) -> np.ndarray:
        """将掩码转换为可显示的 RGB 图像

        Args:
            mask: 灰度掩码 (H, W)

        Returns:
            RGB 格式的掩码图像 (H, W, 3)
        """
        if mask is None:
            return None
        return cv2.cvtColor(mask, cv2.COLOR_GRAY2RGB)

    @staticmethod
    def resize_mask_to_image(mask: np.ndarray,
                             image: np.ndarray) -> np.ndarray:
        """将掩码调整为与图像相同的尺寸

        Args:
            mask: 灰度掩码
            image: 目标图像

        Returns:
            调整大小后的掩码
        """
        if mask is None:
            return None

        img_h, img_w = image.shape[:2]
        mask_h, mask_w = mask.shape[:2]

        if (mask_h, mask_w) != (img_h, img_w):
            mask = cv2.resize(mask, (img_w, img_h),
                              interpolation=cv2.INTER_NEAREST)
        return mask
