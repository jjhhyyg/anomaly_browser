"""统计数据服务"""
from typing import Dict, List
from dataclasses import dataclass

from models.dataset_info import SplitType
from .dataset_manager import DatasetManager


@dataclass
class DatasetStats:
    """数据集统计信息"""
    dataset_name: str
    total_products: int
    total_samples: int
    train_samples: int
    test_samples: int
    defect_types_count: int
    product_stats: Dict[str, 'ProductStats']


@dataclass
class ProductStats:
    """产品统计信息"""
    product_name: str
    train_good: int
    test_good: int
    test_defect: int
    defect_types: Dict[str, int]  # defect_type -> sample_count


class StatsService:
    """统计数据服务

    提供数据集统计分析功能。
    """

    def __init__(self, dataset_manager: DatasetManager):
        """
        Args:
            dataset_manager: 数据集管理器实例
        """
        self.dataset_manager = dataset_manager

    def get_dataset_stats(self, dataset_name: str) -> DatasetStats:
        """获取数据集的统计信息

        Args:
            dataset_name: 数据集名称

        Returns:
            数据集统计信息
        """
        products = self.dataset_manager.get_products(dataset_name)
        product_stats = {}
        total_samples = 0
        train_samples = 0
        test_samples = 0
        all_defect_types = set()

        for product in products:
            pstats = self.get_product_stats(dataset_name, product)
            product_stats[product] = pstats
            total_samples += (pstats.train_good + pstats.test_good +
                              pstats.test_defect)
            train_samples += pstats.train_good
            test_samples += pstats.test_good + pstats.test_defect
            all_defect_types.update(pstats.defect_types.keys())

        return DatasetStats(
            dataset_name=dataset_name,
            total_products=len(products),
            total_samples=total_samples,
            train_samples=train_samples,
            test_samples=test_samples,
            defect_types_count=len(all_defect_types),
            product_stats=product_stats
        )

    def get_product_stats(self, dataset_name: str,
                          product: str) -> ProductStats:
        """获取产品的统计信息

        Args:
            dataset_name: 数据集名称
            product: 产品名称

        Returns:
            产品统计信息
        """
        train_good = 0
        test_good = 0
        test_defect = 0
        defect_types = {}

        splits = self.dataset_manager.get_splits(dataset_name, product)

        # 统计训练集
        if SplitType.TRAIN in splits:
            train_types = self.dataset_manager.get_defect_types(
                dataset_name, product, SplitType.TRAIN
            )
            if 'good' in train_types:
                samples = self.dataset_manager.get_samples(
                    dataset_name, product, SplitType.TRAIN, 'good'
                )
                train_good = len(samples)

        # 统计测试集
        if SplitType.TEST in splits:
            test_types = self.dataset_manager.get_defect_types(
                dataset_name, product, SplitType.TEST
            )
            for dtype in test_types:
                samples = self.dataset_manager.get_samples(
                    dataset_name, product, SplitType.TEST, dtype
                )
                count = len(samples)
                if dtype == 'good':
                    test_good = count
                else:
                    test_defect += count
                    defect_types[dtype] = count

        return ProductStats(
            product_name=product,
            train_good=train_good,
            test_good=test_good,
            test_defect=test_defect,
            defect_types=defect_types
        )

    def get_all_stats(self) -> List[DatasetStats]:
        """获取所有数据集的统计信息

        Returns:
            所有数据集的统计信息列表
        """
        return [
            self.get_dataset_stats(name)
            for name in self.dataset_manager.dataset_names
        ]
