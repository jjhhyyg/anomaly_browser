"""图像加载服务"""
from pathlib import Path
from typing import Optional
from functools import lru_cache
import numpy as np
import cv2

from config import IMAGE_CACHE_SIZE


class ImageLoader:
    """图像加载服务

    提供带 LRU 缓存的图像加载功能。
    """

    def __init__(self, cache_size: int = IMAGE_CACHE_SIZE):
        """
        Args:
            cache_size: 缓存大小
        """
        self._cache_size = cache_size
        # 创建带缓存的加载函数
        self._load_image_cached = lru_cache(maxsize=cache_size)(
            self._load_image_impl
        )
        self._load_mask_cached = lru_cache(maxsize=cache_size)(
            self._load_mask_impl
        )

    def _load_image_impl(self, path_str: str) -> Optional[np.ndarray]:
        """实际的图像加载逻辑（内部使用）"""
        path = Path(path_str)
        if not path.exists():
            return None

        image = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if image is not None:
            # BGR to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        return image

    def _load_mask_impl(self, path_str: str) -> Optional[np.ndarray]:
        """实际的掩码加载逻辑（内部使用）"""
        path = Path(path_str)
        if not path.exists():
            return None

        mask = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        return mask

    def load_image(self, path: Path) -> Optional[np.ndarray]:
        """加载彩色图像

        Args:
            path: 图像文件路径

        Returns:
            RGB 格式的图像数组 (H, W, 3)，加载失败返回 None
        """
        return self._load_image_cached(str(path))

    def load_mask(self, path: Path) -> Optional[np.ndarray]:
        """加载掩码（灰度图）

        Args:
            path: 掩码文件路径

        Returns:
            灰度图像数组 (H, W)，加载失败返回 None
        """
        return self._load_mask_cached(str(path))

    def clear_cache(self):
        """清除所有缓存"""
        self._load_image_cached.cache_clear()
        self._load_mask_cached.cache_clear()

    def get_cache_info(self):
        """获取缓存统计信息"""
        return {
            'image_cache': self._load_image_cached.cache_info(),
            'mask_cache': self._load_mask_cached.cache_info()
        }

    @staticmethod
    def get_image_size(path: Path) -> Optional[tuple]:
        """获取图像尺寸而不加载整个图像

        Args:
            path: 图像文件路径

        Returns:
            (height, width) 元组，失败返回 None
        """
        if not path.exists():
            return None

        # 使用 cv2.imread 的标志位只读取头部信息会更快
        # 但 OpenCV 没有这个功能，所以我们用完整读取
        img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        if img is None:
            return None
        return img.shape[:2]
