"""样本和边界框数据类"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, List, Tuple
from .dataset_info import SplitType


@dataclass
class BoundingBox:
    """边界框"""
    x: int
    y: int
    width: int
    height: int

    @property
    def as_tuple(self) -> Tuple[int, int, int, int]:
        """返回 (x, y, width, height) 元组"""
        return (self.x, self.y, self.width, self.height)

    @property
    def as_xyxy(self) -> Tuple[int, int, int, int]:
        """返回 (x1, y1, x2, y2) 格式"""
        return (self.x, self.y, self.x + self.width, self.y + self.height)


@dataclass
class Sample:
    """样本数据"""
    image_path: Path
    mask_path: Optional[Path]
    defect_type: str
    split: SplitType
    sample_id: str
    product_name: str = ""
    dataset_name: str = ""

    # 缓存的边界框（延迟计算）
    _bboxes: Optional[List[BoundingBox]] = field(default=None, repr=False)

    def __post_init__(self):
        if isinstance(self.image_path, str):
            self.image_path = Path(self.image_path)
        if isinstance(self.mask_path, str):
            self.mask_path = Path(self.mask_path)

    @property
    def has_mask(self) -> bool:
        """是否有掩码文件"""
        return self.mask_path is not None and self.mask_path.exists()

    @property
    def is_defective(self) -> bool:
        """是否为缺陷样本"""
        return self.defect_type.lower() != 'good'

    @property
    def display_name(self) -> str:
        """用于显示的名称"""
        return self.image_path.name
