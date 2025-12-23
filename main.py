#!/usr/bin/env python3
"""
Anomaly Dataset Browser - 工业异常检测数据集浏览器

一个用于浏览和可视化工业异常检测数据集的桌面应用程序。

支持的数据集：
- MVTec_AD
- Visa
- mvtec_loco
- MPDD
- WFDD

使用方法：
    conda activate qt
    python main.py

或者指定数据集目录：
    python main.py /path/to/datasets
"""
import sys
from pathlib import Path

# 将项目目录添加到 Python 路径
PROJECT_DIR = Path(__file__).parent
sys.path.insert(0, str(PROJECT_DIR))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from views.main_window import MainWindow
from controllers.view_controller import ViewController
from config import DEFAULT_DATA_ROOT


def load_stylesheet() -> str:
    """加载样式表"""
    style_path = PROJECT_DIR / "resources" / "styles" / "style.qss"
    if style_path.exists():
        return style_path.read_text()
    return ""


def main():
    """主函数"""
    # 解析命令行参数
    data_root = DEFAULT_DATA_ROOT
    if len(sys.argv) > 1:
        data_root = Path(sys.argv[1])
        if not data_root.exists():
            print(f"Error: Directory not found: {data_root}")
            sys.exit(1)

    # 设置高 DPI 支持（必须在创建 QApplication 之前）
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    # 创建应用
    app = QApplication(sys.argv)
    app.setApplicationName("Anomaly Dataset Browser")

    # 加载样式表
    stylesheet = load_stylesheet()
    if stylesheet:
        app.setStyleSheet(stylesheet)

    # 创建主窗口
    window = MainWindow()

    # 创建控制器
    controller = ViewController(window, data_root)

    # 显示窗口
    window.show()

    # 运行应用
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
