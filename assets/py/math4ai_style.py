"""Basic Math for AI 课程统一几何与科学绘图风格。

一行启用（本地或 Colab 均可）：

    import pathlib, sys
    sys.path.insert(0, str(pathlib.Path.cwd().parent))
    import math4ai_style as m4a
    C = m4a.use()

`use()` 会做三件事：
  1. 应用同目录下的 ``math4ai.mplstyle``；
  2. 注册三个课程色图 ``math4ai``（顺序）、``math4ai_div``（发散）、``math4ai_heat``（密度）；
  3. 返回配色对象 ``C``，方便显式取色：``color=C.crimson``。

同时提供 ``draw_origin_axes(ax)`` 辅助函数，一键绘制穿过原点 (0, 0) 的参考基准线。
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

__all__ = [
    "use",
    "C",
    "COLORS",
    "CYCLE",
    "cmap",
    "use_chinese_font",
    "draw_origin_axes",
    "style_path",
]

STYLE_FILENAME = "math4ai.mplstyle"

COLORS: Dict[str, str] = {
    "navy": "#16324f",        # 主色：原函数 / 主向量 / 目标轨迹
    "navy_light": "#244b73",  # 主色浅调：次要曲线、置信带
    "crimson": "#8c2d19",     # 强调：导数 / 梯度方向 / 极值点
    "gold": "#b45309",        # 次强调：切线近似 / 阈值线
    "teal": "#0f766e",        # 对照曲线 / 正交分量 / 后验分布
    "steel": "#4e7ca8",
    "taupe": "#9a6a4f",
    "sage": "#52796f",
    "slate": "#6b7280",       # 中性：坐标基准线、辅助注释
    "paper": "#faf9f5",       # 浅暖底色
    "ink": "#1e293b",         # 正文字色
    "muted": "#cbd5e1",       # 网格线
}

CYCLE: List[str] = [
    COLORS["navy"],
    COLORS["crimson"],
    COLORS["teal"],
    COLORS["gold"],
    COLORS["steel"],
    COLORS["taupe"],
    COLORS["sage"],
    COLORS["slate"],
]


class _Palette:
    """支持 ``C.navy`` 与 ``C["navy"]`` 两种访问方式。"""

    def __init__(self, colors: Dict[str, str]) -> None:
        self.__dict__.update(colors)

    def __getitem__(self, key: str) -> str:
        return self.__dict__[key]

    def __iter__(self) -> Iterable[str]:
        return iter(self.__dict__.values())

    def __repr__(self) -> str:
        return "Math4AI palette: " + ", ".join(
            f"{k}={v}" for k, v in self.__dict__.items()
        )


C = _Palette(COLORS)

_CMAPS = {
    "math4ai": [COLORS["paper"], "#9db8d2", COLORS["navy_light"], COLORS["navy"]],
    "math4ai_div": [COLORS["crimson"], "#d9a08f", "#f2f0ea", "#7fc0b5", COLORS["teal"]],
    "math4ai_heat": [COLORS["paper"], "#e8c89a", COLORS["gold"], COLORS["crimson"]],
}


def style_path() -> Path:
    """``math4ai.mplstyle`` 的绝对路径。"""
    return Path(__file__).resolve().parent / STYLE_FILENAME


def _register_cmaps() -> None:
    for name, stops in _CMAPS.items():
        for full_name, colors in ((name, stops), (name + "_r", list(reversed(stops)))):
            if full_name in plt.colormaps():
                continue
            created = LinearSegmentedColormap.from_list(full_name, colors)
            try:
                mpl.colormaps.register(created, name=full_name)
            except AttributeError:
                mpl.cm.register_cmap(name=full_name, cmap=created)


def cmap(name: str = "math4ai"):
    """按名字获取课程色图。"""
    _register_cmaps()
    return plt.get_cmap(name)


def use_chinese_font(verbose: bool = False) -> Optional[str]:
    """启用系统中可用的无衬线中文字体，避免中文标题乱码。"""
    from matplotlib import font_manager

    candidates = [
        "Noto Sans CJK SC",
        "Noto Sans SC",
        "Source Han Sans SC",
        "Microsoft YaHei",
        "SimHei",
        "PingFang SC",
        "Heiti SC",
        "WenQuanYi Zen Hei",
    ]
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name] + list(plt.rcParams["font.sans-serif"])
            plt.rcParams["axes.unicode_minus"] = False
            if verbose:
                print(f"中文字体已启用：{name}")
            return name
    if verbose:
        print(
            "未找到中文字体。Colab 上可运行："
            "!apt-get -qq install fonts-noto-cjk 然后重启运行时后重试。"
        )
    return None


def draw_origin_axes(ax: Optional[plt.Axes] = None, lw: float = 0.85) -> plt.Axes:
    """在平面直角坐标系中画出穿过 (0, 0) 的浅灰实线基准轴。"""
    if ax is None:
        ax = plt.gca()
    ax.axhline(0, color=COLORS["slate"], lw=lw, alpha=0.65, zorder=1)
    ax.axvline(0, color=COLORS["slate"], lw=lw, alpha=0.65, zorder=1)
    return ax


def use(chinese: bool = False, verbose: bool = False) -> _Palette:
    """应用课程绘图风格并返回配色对象 ``C``。"""
    path = style_path()
    if path.exists():
        plt.style.use(str(path))
    else:
        plt.rcParams.update({
            "figure.figsize": (5.4, 3.7),
            "figure.dpi": 120,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "font.size": 9.5,
            "axes.labelsize": 10.5,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.titlecolor": COLORS["navy"],
            "axes.edgecolor": "#475569",
            "axes.linewidth": 0.9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.axisbelow": True,
            "axes.grid": True,
            "axes.grid.axis": "both",
            "grid.color": COLORS["muted"],
            "grid.linewidth": 0.6,
            "grid.alpha": 0.5,
            "legend.frameon": False,
            "lines.linewidth": 2.0,
            "lines.markersize": 5.5,
            "axes.prop_cycle": mpl.cycler(color=CYCLE),
        })
    _register_cmaps()
    if chinese:
        use_chinese_font(verbose=verbose)
    if verbose and path.exists():
        print(f"已加载课程绘图风格：{path}")
    return C


def _ensure_importable() -> None:
    root = str(Path(__file__).resolve().parent)
    if root not in sys.path:
        sys.path.insert(0, root)


_ensure_importable()
