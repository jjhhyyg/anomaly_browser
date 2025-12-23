"""数据集管理器"""
from pathlib import Path
from typing import List, Dict, Optional

from models.dataset_info import DatasetInfo, SplitType
from models.sample import Sample
from adapters import AdapterFactory, BaseDatasetAdapter
from config import SUPPORTED_DATASETS


class DatasetManager:
    """数据集管理器

    负责发现、加载和管理数据集。
    """

    def __init__(self, data_root: Path):
        """
        Args:
            data_root: 数据集根目录
        """
        self.data_root = Path(data_root)
        self._datasets: Dict[str, DatasetInfo] = {}
        self._adapters: Dict[str, BaseDatasetAdapter] = {}

    def discover_datasets(self) -> List[DatasetInfo]:
        """发现数据集根目录下的所有支持的数据集

        Returns:
            数据集信息列表
        """
        self._datasets.clear()
        self._adapters.clear()

        if not self.data_root.exists():
            return []

        datasets = []
        for item in self.data_root.iterdir():
            if not item.is_dir() or item.name.startswith('.'):
                continue

            if item.name in SUPPORTED_DATASETS:
                adapter = AdapterFactory.create(item.name, item)
                if adapter:
                    products = adapter.get_products()
                    dataset_info = DatasetInfo(
                        name=item.name,
                        path=item,
                        products=products
                    )
                    self._datasets[item.name] = dataset_info
                    self._adapters[item.name] = adapter
                    datasets.append(dataset_info)

        return sorted(datasets, key=lambda d: d.name)

    def get_dataset(self, name: str) -> Optional[DatasetInfo]:
        """获取指定名称的数据集信息"""
        return self._datasets.get(name)

    def get_adapter(self, dataset_name: str) -> Optional[BaseDatasetAdapter]:
        """获取数据集对应的适配器"""
        return self._adapters.get(dataset_name)

    def get_products(self, dataset_name: str) -> List[str]:
        """获取数据集的所有产品类别"""
        adapter = self.get_adapter(dataset_name)
        if adapter:
            return adapter.get_products()
        return []

    def get_splits(self, dataset_name: str, product: str) -> List[SplitType]:
        """获取产品可用的数据划分"""
        adapter = self.get_adapter(dataset_name)
        if adapter:
            return adapter.get_splits(product)
        return []

    def get_defect_types(self, dataset_name: str, product: str,
                         split: SplitType) -> List[str]:
        """获取缺陷类型列表"""
        adapter = self.get_adapter(dataset_name)
        if adapter:
            return adapter.get_defect_types(product, split)
        return []

    def get_samples(self, dataset_name: str, product: str,
                    split: SplitType, defect_type: str) -> List[Sample]:
        """获取样本列表"""
        adapter = self.get_adapter(dataset_name)
        if adapter:
            return adapter.get_samples(product, split, defect_type)
        return []

    @property
    def dataset_names(self) -> List[str]:
        """获取所有已发现的数据集名称"""
        return sorted(self._datasets.keys())
