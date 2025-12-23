"""数据集适配器抽象基类"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional

from models.dataset_info import SplitType
from models.sample import Sample


class BaseDatasetAdapter(ABC):
    """数据集适配器抽象基类

    不同数据集的结构可能有所不同，适配器负责将这些差异
    封装起来，对外提供统一的访问接口。
    """

    def __init__(self, dataset_path: Path, dataset_name: str):
        """
        Args:
            dataset_path: 数据集根目录路径
            dataset_name: 数据集名称
        """
        self.dataset_path = Path(dataset_path)
        self.dataset_name = dataset_name

    @abstractmethod
    def get_products(self) -> List[str]:
        """获取所有产品类别名称

        Returns:
            产品类别名称列表
        """
        pass

    @abstractmethod
    def get_splits(self, product: str) -> List[SplitType]:
        """获取指定产品可用的数据划分

        Args:
            product: 产品类别名称

        Returns:
            可用的划分类型列表（TRAIN/TEST）
        """
        pass

    @abstractmethod
    def get_defect_types(self, product: str, split: SplitType) -> List[str]:
        """获取缺陷类型列表

        Args:
            product: 产品类别名称
            split: 数据划分类型

        Returns:
            缺陷类型列表（包含 'good'）
        """
        pass

    @abstractmethod
    def get_samples(self, product: str, split: SplitType,
                    defect_type: str) -> List[Sample]:
        """获取指定条件下的所有样本

        Args:
            product: 产品类别名称
            split: 数据划分类型
            defect_type: 缺陷类型

        Returns:
            样本列表
        """
        pass

    @abstractmethod
    def get_mask_path(self, product: str, defect_type: str,
                      sample_id: str) -> Optional[Path]:
        """获取样本对应的掩码路径

        Args:
            product: 产品类别名称
            defect_type: 缺陷类型
            sample_id: 样本ID（不含扩展名）

        Returns:
            掩码文件路径，如果不存在则返回 None
        """
        pass

    def _is_hidden(self, path: Path) -> bool:
        """检查是否为隐藏文件/目录"""
        return path.name.startswith('.')

    def _get_subdirs(self, path: Path) -> List[str]:
        """获取目录下的所有非隐藏子目录名"""
        if not path.exists():
            return []
        return sorted([
            d.name for d in path.iterdir()
            if d.is_dir() and not self._is_hidden(d)
        ])

    def _get_image_files(self, path: Path) -> List[Path]:
        """获取目录下的所有图像文件"""
        if not path.exists():
            return []
        extensions = {'.png', '.jpg', '.jpeg', '.PNG', '.JPG', '.JPEG'}
        return sorted([
            f for f in path.iterdir()
            if f.is_file() and f.suffix in extensions
        ])
