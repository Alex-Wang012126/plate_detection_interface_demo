"""内置展示样本：配置既有结果图片、判决与说明，不包含算法实现。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class DemoCase:
    key: str
    label: str
    channel: str
    plate: str
    color: str
    plate_type: str
    is_forged: bool
    verdict: str
    tamper_type: str
    positions: tuple[int, ...]
    input_path: Path
    detection_path: Optional[Path]
    standardized_path: Optional[Path]
    binary_path: Optional[Path]
    segmentation_path: Optional[Path]
    char_paths: tuple[Path, ...]
    chars: tuple[str, ...]
    detection_note: str
    evidence_note: str


CASES = {
    "normal": DemoCase(
        key="normal",
        label="正常蓝牌 · 可见光",
        channel="可见光",
        plate="京P·83T88",
        color="蓝牌",
        plate_type="小型汽车号牌",
        is_forged=False,
        verdict="未检出伪造",
        tamper_type="无异常证据",
        positions=(),
        input_path=ROOT / "assets/normal/input.png",
        detection_path=ROOT / "assets/normal/input.png",
        standardized_path=ROOT / "assets/normal/standardized.png",
        binary_path=ROOT / "assets/normal/binary.png",
        segmentation_path=ROOT / "assets/normal/segmentation.png",
        char_paths=tuple((ROOT / "assets/normal/chars" / f"image{i}.png") for i in range(39, 46)),
        chars=tuple("京P83T88"),
        detection_note="项目归档结果 · 输入素材已包含 HyperLPR3 检测框与四角点标注，界面直接读取该图片。",
        evidence_note="该可见光样本没有配对红外图，因此不生成红外暗区判决；字符分割与编码规则结果正常。",
    ),
    "magnetic": DemoCase(
        key="magnetic",
        label="贴片盖字 · 850 nm 红外",
        channel="红外 850 nm",
        plate="鲁D·W1□5N",
        color="蓝牌（红外图）",
        plate_type="小型汽车号牌",
        is_forged=True,
        verdict="检出伪造",
        tamper_type="磁贴 / 贴片遮挡",
        positions=(5,),
        input_path=ROOT / "assets/magnetic/input.png",
        detection_path=ROOT / "assets/magnetic/input.png",
        standardized_path=ROOT / "assets/magnetic/standardized.png",
        binary_path=ROOT / "assets/magnetic/binary.png",
        segmentation_path=ROOT / "assets/magnetic/segmentation.png",
        char_paths=tuple((ROOT / "assets/magnetic/chars" / f"image{i}.png") for i in range(89, 96)),
        chars=("鲁", "D", "W", "1", "□", "5", "N"),
        detection_note="项目归档结果 · 输入素材已包含红外车牌定位标注，界面直接读取该图片。",
        evidence_note="第 5 位字符格内缺少有效反光字形，红框标出缺失区域；符合贴片盖住整字的归档证据。",
    ),
    "adhesive": DemoCase(
        key="adhesive",
        label="胶条加一笔 · 850 nm 红外",
        channel="红外 850 nm",
        plate="鲁D·W105N",
        color="蓝牌（红外图）",
        plate_type="小型汽车号牌",
        is_forged=True,
        verdict="检出伪造",
        tamper_type="胶条加一笔 / 涂改",
        positions=(5,),
        input_path=ROOT / "assets/adhesive/input.png",
        detection_path=None,
        standardized_path=ROOT / "assets/adhesive/standardized.png",
        binary_path=None,
        segmentation_path=None,
        char_paths=(),
        chars=tuple("鲁DW105N"),
        detection_note="当前仅提供近标准化牌面裁剪，未提供独立定位图；对应区域留空。",
        evidence_note="第 5 位附近出现局部异常暗区，红框标出附加笔画区域；暗区证据支持胶条加一笔的归档结论。",
    ),
}


CASE_BY_LABEL = {case.label: case for case in CASES.values()}
DEFAULT_CASE_LABEL = CASES["normal"].label
