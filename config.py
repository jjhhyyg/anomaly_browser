"""应用程序配置常量"""
from pathlib import Path

# 默认数据集根目录
DEFAULT_DATA_ROOT = Path(__file__).parent.parent

# 支持的数据集名称
SUPPORTED_DATASETS = ["MVTec_AD", "Visa", "mvtec_loco", "MPDD", "WFDD"]

# 图像缓存大小
IMAGE_CACHE_SIZE = 100

# 缩略图大小
THUMBNAIL_SIZE = (80, 80)

# 默认掩码颜色 (R, G, B)
DEFAULT_MASK_COLOR = (255, 0, 0)

# 默认掩码透明度
DEFAULT_MASK_OPACITY = 0.4

# 默认 bbox 颜色 (R, G, B)
DEFAULT_BBOX_COLOR = (0, 255, 0)

# bbox 线宽
DEFAULT_BBOX_THICKNESS = 2

# 最小连通区域面积（用于过滤噪声）
MIN_CONTOUR_AREA = 10

# 窗口默认大小
DEFAULT_WINDOW_WIDTH = 1400
DEFAULT_WINDOW_HEIGHT = 900
