"""MVTec_AD、MPDD、WFDD 数据集适配器

这些数据集遵循标准的 MVTec 目录结构：
    product/
    ├── train/
    │   └── good/
    ├── test/
    │   ├── good/
    │   └── defect_type/
    └── ground_truth/
        └── defect_type/
            └── xxx_mask.png
"""
from pathlib import Path
from typing import List, Optional

from models.dataset_info import SplitType
from models.sample import Sample
from .base_adapter import BaseDatasetAdapter


class MVTecAdapter(BaseDatasetAdapter):
    """MVTec 标准结构适配器

    适用于 MVTec_AD、MPDD、WFDD 等遵循标准结构的数据集。
    """

    def get_products(self) -> List[str]:
        """获取所有产品类别"""
        return self._get_subdirs(self.dataset_path)

    def get_splits(self, product: str) -> List[SplitType]:
        """获取产品可用的数据划分"""
        product_path = self.dataset_path / product
        splits = []
        if (product_path / 'train').exists():
            splits.append(SplitType.TRAIN)
        if (product_path / 'test').exists():
            splits.append(SplitType.TEST)
        return splits

    def get_defect_types(self, product: str, split: SplitType) -> List[str]:
        """获取缺陷类型列表"""
        split_path = self.dataset_path / product / split.value
        types = self._get_subdirs(split_path)

        # 确保 'good' 在列表最前面
        if 'good' in types:
            types.remove('good')
            types.insert(0, 'good')

        return types

    def get_samples(self, product: str, split: SplitType,
                    defect_type: str) -> List[Sample]:
        """获取指定条件下的所有样本"""
        image_dir = self.dataset_path / product / split.value / defect_type
        samples = []

        for img_file in self._get_image_files(image_dir):
            sample_id = img_file.stem
            mask_path = self.get_mask_path(product, defect_type, sample_id)

            samples.append(Sample(
                image_path=img_file,
                mask_path=mask_path,
                defect_type=defect_type,
                split=split,
                sample_id=sample_id,
                product_name=product,
                dataset_name=self.dataset_name
            ))

        return samples

    def get_mask_path(self, product: str, defect_type: str,
                      sample_id: str) -> Optional[Path]:
        """获取掩码路径"""
        # 正常样本没有掩码
        if defect_type.lower() == 'good':
            return None

        # 标准命名：{sample_id}_mask.png
        mask_path = (self.dataset_path / product / 'ground_truth' /
                     defect_type / f'{sample_id}_mask.png')

        if mask_path.exists():
            return mask_path

        # 尝试不带 _mask 后缀
        mask_path_alt = (self.dataset_path / product / 'ground_truth' /
                         defect_type / f'{sample_id}.png')
        if mask_path_alt.exists():
            return mask_path_alt

        return None
