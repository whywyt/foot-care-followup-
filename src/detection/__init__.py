"""检测与分级模块。"""

from .yolo_detector import UlcerDetector, DetectionResult
from .wagner_grade import WagnerGrade, UlcerFeatures, grade_ulcer

__all__ = [
    "UlcerDetector",
    "DetectionResult",
    "WagnerGrade",
    "UlcerFeatures",
    "grade_ulcer",
]
