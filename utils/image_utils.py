"""图像处理工具函数"""
from typing import Optional
import numpy as np
from PySide6.QtGui import QImage, QPixmap


def numpy_to_qimage(array: np.ndarray) -> Optional[QImage]:
    """将 NumPy 数组转换为 QImage

    Args:
        array: NumPy 图像数组
            - RGB 图像: (H, W, 3) uint8
            - 灰度图像: (H, W) uint8

    Returns:
        QImage 对象，失败返回 None
    """
    if array is None:
        return None

    # 确保是连续内存布局
    if not array.flags['C_CONTIGUOUS']:
        array = np.ascontiguousarray(array)

    if len(array.shape) == 2:
        # 灰度图像
        h, w = array.shape
        bytes_per_line = w
        return QImage(array.data, w, h, bytes_per_line,
                      QImage.Format.Format_Grayscale8)
    elif len(array.shape) == 3:
        h, w, ch = array.shape
        if ch == 3:
            # RGB 图像
            bytes_per_line = 3 * w
            return QImage(array.data, w, h, bytes_per_line,
                          QImage.Format.Format_RGB888)
        elif ch == 4:
            # RGBA 图像
            bytes_per_line = 4 * w
            return QImage(array.data, w, h, bytes_per_line,
                          QImage.Format.Format_RGBA8888)

    return None


def qimage_to_numpy(qimage: QImage) -> Optional[np.ndarray]:
    """将 QImage 转换为 NumPy 数组

    Args:
        qimage: QImage 对象

    Returns:
        NumPy 图像数组
    """
    if qimage is None or qimage.isNull():
        return None

    # 转换为 RGB888 格式
    qimage = qimage.convertToFormat(QImage.Format.Format_RGB888)

    width = qimage.width()
    height = qimage.height()
    bytes_per_line = qimage.bytesPerLine()

    ptr = qimage.bits()
    arr = np.array(ptr).reshape(height, bytes_per_line)
    # 去除每行末尾的填充字节
    arr = arr[:, :width * 3].reshape(height, width, 3)

    return arr.copy()


def numpy_to_qpixmap(array: np.ndarray) -> Optional[QPixmap]:
    """将 NumPy 数组转换为 QPixmap

    Args:
        array: NumPy 图像数组

    Returns:
        QPixmap 对象
    """
    qimage = numpy_to_qimage(array)
    if qimage is None:
        return None
    return QPixmap.fromImage(qimage)


def resize_for_display(image: np.ndarray, max_size: int = 800) -> np.ndarray:
    """调整图像大小以适应显示

    Args:
        image: 输入图像
        max_size: 最大边长

    Returns:
        调整大小后的图像
    """
    import cv2

    h, w = image.shape[:2]
    if max(h, w) <= max_size:
        return image

    scale = max_size / max(h, w)
    new_w = int(w * scale)
    new_h = int(h * scale)

    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
