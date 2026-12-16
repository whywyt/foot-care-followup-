"""轻量化 YOLO 溃疡检测器。

对 Ultralytics YOLOv8 的薄封装：负责加载模型、执行推理并输出结构化的
检测结果。若未安装 ultralytics 或缺少权重，可退化为空检测，便于在
无模型环境下运行演示与测试。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class DetectionResult:
    """单个溃疡区域的检测结果。"""

    bbox: tuple[float, float, float, float]  # x_min, y_min, x_max, y_max
    confidence: float
    area_px: float
    area_cm2: float

    @property
    def center(self) -> tuple[float, float]:
        """返回边界框中心点。"""
        x1, y1, x2, y2 = self.bbox
        return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)


class UlcerDetector:
    """轻量化 YOLO 溃疡检测器。

    参数:
        model_path: 模型权重路径，例如 ``yolov8n.pt``。
        conf_threshold: 置信度阈值。
        iou_threshold: NMS IoU 阈值。
        cm2_per_pixel: 像素到平方厘米的面积换算系数。
        device: 推理设备，``auto`` / ``cpu`` / ``cuda``。
    """

    def __init__(
        self,
        model_path: str = "yolov8n.pt",
        conf_threshold: float = 0.25,
        iou_threshold: float = 0.45,
        cm2_per_pixel: float = 0.0009,
        device: str = "auto",
    ) -> None:
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.cm2_per_pixel = cm2_per_pixel
        self.device = device
        self._model: Any | None = None
        self._load_error: str | None = None

    def load_model(self) -> bool:
        """尝试加载 YOLO 模型，成功返回 True。"""
        try:
            from ultralytics import YOLO  # type: ignore
        except ImportError:
            self._load_error = "未安装 ultralytics，无法加载模型"
            return False

        if not Path(self.model_path).exists():
            self._load_error = f"模型权重不存在: {self.model_path}"
            return False

        try:
            self._model = YOLO(self.model_path)
            return True
        except Exception as exc:  # pragma: no cover - 依赖真实模型
            self._load_error = f"模型加载失败: {exc}"
            return False

    def detect(self, image: Any) -> list[DetectionResult]:
        """对图像执行检测，返回检测结果列表。

        未成功加载模型时返回空列表，保证上层流程可用。
        """
        if self._model is None and not self.load_model():
            return []

        results = self._model(
            image,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            device=self.device,
            verbose=False,
        )

        detections: list[DetectionResult] = []
        for result in results:
            boxes = getattr(result, "boxes", None)
            if boxes is None:
                continue
            for box in boxes:
                x1, y1, x2, y2 = (float(v) for v in box.xyxy[0].tolist())
                confidence = float(box.conf[0].item())
                area_px = max(0.0, x2 - x1) * max(0.0, y2 - y1)
                detections.append(
                    DetectionResult(
                        bbox=(x1, y1, x2, y2),
                        confidence=confidence,
                        area_px=area_px,
                        area_cm2=area_px * self.cm2_per_pixel,
                    )
                )
        return detections
