"""图像处理与面积换算工具。"""

from __future__ import annotations

from typing import Any


def bbox_area_px(bbox: tuple[float, float, float, float]) -> float:
    """计算边界框的像素面积。"""
    x1, y1, x2, y2 = bbox
    return max(0.0, x2 - x1) * max(0.0, y2 - y1)


def pixels_to_cm2(area_px: float, cm2_per_pixel: float) -> float:
    """将像素面积换算为平方厘米。"""
    return area_px * cm2_per_pixel


def load_image(path: str) -> Any:
    """使用 OpenCV 读取图像，返回 BGR 数组。"""
    import cv2  # 延迟导入，便于无依赖环境运行其他模块

    image = cv2.imread(path)
    if image is None:
        raise FileNotFoundError(f"无法读取图像: {path}")
    return image
