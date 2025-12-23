# 异常检测数据集浏览器

一款专业的工业异常检测数据集可视化桌面应用程序。基于 Python 和 PySide6 构建，为 MVTec AD、MPDD、WFDD、VisA、MVTec LOCO 等数据集提供直观的浏览和分析功能。

## 功能特性

### 数据浏览
- **多级导航**：数据集 → 产品类别 → 训练/测试集 → 缺陷类型 → 样本
- **缩略图导航栏**：快速浏览当前缺陷类型下的所有样本
- **键盘快捷键**：使用方向键（←/→）快速切换样本

### 可视化模式
1. **重叠模式 (Overlay)**：在原图上叠加掩码和边界框
2. **并排模式 (Side-by-Side)**：三列对比显示（原图 | 掩码 | 标注图）

### 自定义选项
- 掩码和边界框显示开关
- 掩码颜色选择（RGB 颜色拾取器）
- 掩码透明度调节（0.0 - 1.0）

### 分析与导出
- **统计信息对话框** (Ctrl+I)：数据集/产品/缺陷类型统计
- **导出当前视图** (Ctrl+E)：保存可视化结果到文件

## 支持的数据集

| 数据集 | 适配器 | 说明 |
|--------|--------|------|
| MVTec AD | MVTecAdapter | 工业异常检测基准数据集 |
| MPDD | MVTecAdapter | MVTec 兼容格式 |
| WFDD | MVTecAdapter | MVTec 兼容格式 |
| VisA | VisaAdapter | Visual Anomaly 数据集 |
| MVTec LOCO | MVTecLocoAdapter | 逻辑约束数据集 |

## 安装

### 环境要求
- Python 3.8+
- Conda（推荐）或 pip

### 安装步骤

```bash
# 克隆仓库
git clone <repository-url>
cd anomaly_browser

# 创建 conda 环境（推荐）
conda create -n qt python=3.10
conda activate qt

# 安装依赖
pip install PySide6 numpy opencv-python
```

## 使用方法

### 基本用法

```bash
# 使用默认数据目录（项目父目录）
python main.py

# 指定自定义数据目录
python main.py /path/to/datasets
```

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| `←` / `→` | 上一个 / 下一个样本 |
| `Ctrl+0` | 适应窗口 |
| `Ctrl+=` | 放大 |
| `Ctrl+-` | 缩小 |
| `Ctrl+I` | 显示统计信息 |
| `Ctrl+E` | 导出当前视图 |
| `Ctrl+O` | 打开目录 |
| `Ctrl+Q` | 退出程序 |

### 鼠标操作
- **滚轮**：缩放图像
- **拖拽**：平移图像

## 项目结构

```
anomaly_browser/
├── main.py                     # 应用程序入口
├── config.py                   # 全局配置常量
├── adapters/                   # 数据集适配器（工厂模式）
│   ├── adapter_factory.py      # 适配器工厂
│   ├── base_adapter.py         # 抽象基类
│   ├── mvtec_adapter.py        # MVTec/MPDD/WFDD 适配器
│   ├── visa_adapter.py         # VisA 适配器
│   └── mvtec_loco_adapter.py   # MVTec LOCO 适配器
├── models/                     # 数据模型
│   ├── dataset_info.py         # 数据集和产品信息类
│   └── sample.py               # 样本和边界框类
├── services/                   # 业务逻辑层
│   ├── dataset_manager.py      # 数据集发现和管理
│   ├── image_loader.py         # 图像加载（带 LRU 缓存）
│   ├── mask_processor.py       # 掩码处理和叠加
│   ├── stats_service.py        # 统计计算服务
│   └── export_service.py       # 图像导出服务
├── views/                      # GUI 组件（Qt）
│   ├── main_window.py          # 主窗口
│   ├── control_panel.py        # 左侧控制面板
│   ├── image_viewer.py         # 重叠模式查看器
│   ├── sidebyside_viewer.py    # 并排模式查看器
│   ├── thumbnail_strip.py      # 缩略图导航条
│   └── stats_dialog.py         # 统计信息对话框
├── controllers/                # 控制器层
│   └── view_controller.py      # 主控制器
├── utils/                      # 工具函数
│   ├── image_utils.py          # 图像处理工具
│   └── qt_utils.py             # Qt 辅助函数
└── resources/
    └── styles/
        └── style.qss           # Qt 样式表
```

## 架构设计

本应用采用 **MVC（模型-视图-控制器）** 模式，并额外添加了 **服务层** 和 **适配器层**：

```
┌─────────────────────────────────────────────────────┐
│                     视图层                          │
│   (MainWindow, ImageViewer, ControlPanel 等)        │
└─────────────────────┬───────────────────────────────┘
                      │ Qt 信号
┌─────────────────────▼───────────────────────────────┐
│                    控制器层                         │
│                (ViewController)                     │
└─────────────────────┬───────────────────────────────┘
                      │ 协调调用
┌─────────────────────▼───────────────────────────────┐
│                     服务层                          │
│   (DatasetManager, ImageLoader, MaskProcessor)      │
└─────────────────────┬───────────────────────────────┘
                      │ 使用
┌─────────────────────▼───────────────────────────────┐
│                    适配器层                         │
│   (MVTecAdapter, VisaAdapter, MVTecLocoAdapter)     │
└─────────────────────┬───────────────────────────────┘
                      │ 操作
┌─────────────────────▼───────────────────────────────┐
│                     模型层                          │
│        (DatasetInfo, ProductInfo, Sample)           │
└─────────────────────────────────────────────────────┘
```

## 开发指南

### 添加新的数据集适配器

1. 在 `adapters/` 目录下创建新的适配器文件：

```python
# adapters/my_adapter.py
from adapters.base_adapter import BaseAdapter
from models.sample import Sample

class MyAdapter(BaseAdapter):
    """自定义数据集适配器"""

    def get_products(self) -> list[str]:
        """返回产品类别列表"""
        # 扫描数据集目录，返回所有产品名称
        pass

    def get_splits(self, product: str) -> list[str]:
        """返回数据划分列表"""
        # 通常返回 ['train', 'test']
        pass

    def get_defect_types(self, product: str, split: str) -> list[str]:
        """返回缺陷类型列表"""
        # 返回所有缺陷类型，包括 'good'
        pass

    def get_samples(self, product: str, split: str, defect_type: str) -> list[Sample]:
        """返回样本列表"""
        # 构建 Sample 对象列表
        # Sample 包含: image_path, mask_path(可选), defect_type, name
        pass
```

2. 在 `adapters/adapter_factory.py` 中注册新适配器：

```python
from adapters.my_adapter import MyAdapter

ADAPTER_MAP = {
    # ... 现有适配器
    'my_dataset': MyAdapter,
}
```

### 扩展可视化功能

若需添加新的可视化特性，修改相应的服务或视图：

- **MaskProcessor**：添加新的叠加/标注方法
- **ImageViewer / SideBySideViewer**：添加新的显示模式
- **ControlPanel**：添加新功能的 UI 控件

### 配置参数

编辑 `config.py` 修改默认设置：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `IMAGE_CACHE_SIZE` | 100 | 图像 LRU 缓存大小 |
| `THUMBNAIL_SIZE` | (80, 80) | 缩略图尺寸 |
| `DEFAULT_MASK_COLOR` | (255, 0, 0) | 掩码叠加颜色（红色） |
| `DEFAULT_MASK_OPACITY` | 0.4 | 掩码透明度 |
| `DEFAULT_BBOX_COLOR` | (0, 255, 0) | 边界框颜色（绿色） |
| `DEFAULT_BBOX_THICKNESS` | 2 | 边界框线宽 |
| `MIN_CONTOUR_AREA` | 10 | 最小有效缺陷区域面积 |
| `DEFAULT_WINDOW_WIDTH` | 1400 | 窗口默认宽度 |
| `DEFAULT_WINDOW_HEIGHT` | 900 | 窗口默认高度 |

### 代码规范

- 使用类型提示（Type Hints）标注函数参数和返回值
- 遵循 PEP 8 命名规范
- 为类和复杂方法添加文档字符串（Docstring）
- UI 逻辑放在 views 层，业务逻辑放在 services 层
- 保持模块间的低耦合

### 核心技术实现

#### 图像缓存策略

```python
# ImageLoader 使用 functools.lru_cache 实现缓存
from functools import lru_cache

@lru_cache(maxsize=100)
def _load_image_cached(path: str) -> np.ndarray:
    return cv2.imread(path)
```

- 缓存最多 100 张图像
- 自动释放最久未使用的缓存
- 显著提升快速导航时的性能

#### 掩码处理流程

```
加载掩码（灰度图）
    ↓
调整尺寸（与原图一致）
    ↓
轮廓检测（OpenCV findContours）
    ↓
计算边界框（过滤小于 MIN_CONTOUR_AREA 的区域）
    ↓
生成叠加图像（RGB 混合）
    ↓
绘制边界框（绿色矩形）
```

#### 图像显示组件

- 使用 `QGraphicsView` + `QGraphicsScene` + `QGraphicsPixmapItem`
- 支持大范围缩放（0.1x - 10x）
- 鼠标拖拽平移（ScrollHandDrag 模式）
- 锚点跟随鼠标位置进行缩放

#### 信号-槽机制

```
ControlPanel 发出信号 → ViewController 监听处理
                            ↓
                    调用相应 Service
                            ↓
                    更新 View 显示
```

## 依赖说明

| 包名 | 用途 |
|------|------|
| PySide6 | Qt GUI 框架 |
| NumPy | 数值计算 |
| OpenCV (cv2) | 图像处理 |

## 常见问题

### Q: 如何添加对新数据集格式的支持？
A: 参考「开发指南 - 添加新的数据集适配器」章节，实现 `BaseAdapter` 接口并在工厂类中注册。

### Q: 如何修改默认掩码颜色？
A: 编辑 `config.py` 中的 `DEFAULT_MASK_COLOR`，或在运行时通过控制面板的颜色选择器修改。

### Q: 程序启动时找不到数据集？
A: 确保数据集目录结构符合支持的格式，或通过命令行参数指定正确的数据根目录。

## 许可证

本项目仅用于研究和教育目的。

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 更新日志

| 版本 | 更新内容 |
|------|----------|
| v1.0 | 初始版本：基础浏览功能、重叠/并排模式、统计和导出 |
| v1.1 | 修复 UI bug，添加方向键快捷导航支持 |
| v1.2 | 修复 ComboBox 悬停显示问题 |
| v1.3 | 修复 macOS mach port 相关错误 |
