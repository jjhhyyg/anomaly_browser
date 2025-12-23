"""适配器工厂模块"""
from pathlib import Path
from typing import Optional

from .base_adapter import BaseDatasetAdapter
from .mvtec_adapter import MVTecAdapter
from .visa_adapter import VisaAdapter
from .mvtec_loco_adapter import MVTecLocoAdapter


class AdapterFactory:
    """适配器工厂

    根据数据集名称创建对应的适配器实例。
    """

    # 数据集名称到适配器类的映射
    ADAPTER_MAP = {
        'MVTec_AD': MVTecAdapter,
        'MPDD': MVTecAdapter,
        'WFDD': MVTecAdapter,
        'Visa': VisaAdapter,
        'mvtec_loco': MVTecLocoAdapter,
    }

    @classmethod
    def create(cls, dataset_name: str,
               dataset_path: Path) -> Optional[BaseDatasetAdapter]:
        """创建数据集适配器

        Args:
            dataset_name: 数据集名称
            dataset_path: 数据集根目录路径

        Returns:
            对应的适配器实例，如果不支持则返回 None
        """
        adapter_class = cls.ADAPTER_MAP.get(dataset_name)
        if adapter_class is None:
            return None
        return adapter_class(dataset_path, dataset_name)

    @classmethod
    def is_supported(cls, dataset_name: str) -> bool:
        """检查是否支持指定的数据集"""
        return dataset_name in cls.ADAPTER_MAP

    @classmethod
    def supported_datasets(cls) -> list:
        """获取支持的数据集名称列表"""
        return list(cls.ADAPTER_MAP.keys())
