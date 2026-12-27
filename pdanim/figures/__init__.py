"""素材: 単体で貼れて、動画にも埋め込む動く図。

FIGURES に登録した図は、`make.py assets` で GIF・MP4・PNG になり、動画のシーンでも同じ図を描く。
"""

from .apd import Apd
from .base import Figure
from .hpd import Hpd
from .hpd_parts import Avalanche, DeadLayer, HpdTube, XrayFeedback
from .mppc import Mppc
from .pd import Pd
from .pmt import Pmt

DETECTORS = [Pd, Apd, Pmt, Mppc, Hpd]                       # 比較表の列の順
FIGURES = {F.key: F for F in [*DETECTORS, HpdTube, DeadLayer, Avalanche, XrayFeedback]}

__all__ = ["DETECTORS", "FIGURES", "Figure"]
