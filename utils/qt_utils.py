"""Qt 相关工具函数"""
from PySide6.QtWidgets import QFrame, QLabel
from PySide6.QtCore import Qt


def create_separator() -> QFrame:
    """创建水平分割线

    Returns:
        QFrame 分割线控件
    """
    separator = QFrame()
    separator.setFrameShape(QFrame.Shape.HLine)
    separator.setFrameShadow(QFrame.Shadow.Sunken)
    return separator


def create_label(text: str, bold: bool = False) -> QLabel:
    """创建标签

    Args:
        text: 标签文本
        bold: 是否加粗

    Returns:
        QLabel 控件
    """
    label = QLabel(text)
    if bold:
        font = label.font()
        font.setBold(True)
        label.setFont(font)
    return label


def create_header_label(text: str) -> QLabel:
    """创建标题标签

    Args:
        text: 标签文本

    Returns:
        带样式的 QLabel 控件
    """
    label = QLabel(text)
    label.setStyleSheet("""
        QLabel {
            font-size: 13px;
            font-weight: bold;
            color: #333;
            padding: 5px 0;
        }
    """)
    return label
