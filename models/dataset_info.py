"""数据集和产品信息数据类"""
from dataclasses import dataclass, field
from typing import List
from pathlib import Path
from enum import Enum


class SplitType(Enum):
    """数据划分类型"""
    TRAIN = "train"
    TEST = "test"


@dataclass
class DatasetInfo:
    """数据集信息"""
    name: str
    path: Path
    products: List[str] = field(default_factory=list)

    def __post_init__(self):
        if isinstance(self.path, str):
            self.path = Path(self.path)


@dataclass
class ProductInfo:
    """产品类别信息"""
    name: str
    dataset_name: str
    dataset_path: Path
    available_splits: List[SplitType] = field(default_factory=list)
    defect_types: List[str] = field(default_factory=list)

    @property
    def path(self) -> Path:
        return self.dataset_path / self.name
