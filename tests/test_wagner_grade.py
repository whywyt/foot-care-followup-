"""Wagner 分级逻辑单元测试。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.detection import UlcerFeatures, WagnerGrade, grade_ulcer


def test_no_ulcer_is_grade_0() -> None:
    grade, _ = grade_ulcer(UlcerFeatures(has_ulcer=False))
    assert grade == WagnerGrade.GRADE_0


def test_superficial_ulcer_is_grade_1() -> None:
    grade, _ = grade_ulcer(UlcerFeatures(depth_mm=1.0))
    assert grade == WagnerGrade.GRADE_1


def test_deep_ulcer_is_grade_2() -> None:
    grade, _ = grade_ulcer(UlcerFeatures(depth_mm=6.0))
    assert grade == WagnerGrade.GRADE_2


def test_infection_with_depth_is_grade_3() -> None:
    grade, _ = grade_ulcer(
        UlcerFeatures(depth_mm=4.0, has_infection=True)
    )
    assert grade == WagnerGrade.GRADE_3


def test_osteomyelitis_is_grade_3() -> None:
    grade, _ = grade_ulcer(UlcerFeatures(has_osteomyelitis=True))
    assert grade == WagnerGrade.GRADE_3


def test_local_gangrene_is_grade_4() -> None:
    grade, _ = grade_ulcer(UlcerFeatures(has_gangrene=True))
    assert grade == WagnerGrade.GRADE_4


def test_extensive_gangrene_is_grade_5() -> None:
    grade, _ = grade_ulcer(
        UlcerFeatures(has_gangrene=True, gangrene_extensive=True)
    )
    assert grade == WagnerGrade.GRADE_5
