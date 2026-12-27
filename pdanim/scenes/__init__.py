"""動画の一覧。シーンの並びはここで決める。"""

from ..scene import SCENES, Video
from . import detectors, history, hpd1, hpd2, hpd3  # noqa: F401  (シーンの登録)

VIDEOS = {v.key: v for v in [
    Video("history", "光検出器の歴史", ["hist_title", "hist_ideal", "hist_eras", "hist_vacuum", "hist_semi", "hist_hybrid", "hist_image", "hist_infrared", "hist_count",
                                 "hist_timeline", "hist_eff", "hist_now", "hist_paths"]),
    Video("detectors", "5 つの光検出器の比較", ["det_title", "det_ideal", "det_pd", "det_apd", "det_pmt", "det_mppc", "det_hpd",
                                      "det_compare", "det_readout", "det_summary"]),
    Video("hpd1", "HPD の説明 第 1 部 原理とゲイン", [
        "hpd1_title", "hpd1_ch0", "i_hpd", "i_compare", "hpd1_ch1", "s_struct", "s_gain", "s_line", "hpd1_ch2", "e_track", "e_depth",
        "e_back", "e_formula", "hpd1_ch3", "d_layer", "d_eta", "d_hist", "d_design", "hpd1_end"]),
    Video("hpd2", "HPD の説明 第 2 部 なだれ増倍と波高分布", [
        "hpd2_title", "hpd2_ch4", "a_struct", "a_basic", "a_total", "a_drop", "a_model", "a_self", "hpd2_ch5", "p_spec", "p_ad",
        "p_noise", "p_adv", "p_sim", "p_match", "p_multi", "p_sum", "hpd2_end"]),
    Video("hpd3", "HPD の説明 第 3 部 X 線フィードバックとまとめ", [
        "hpd3_title", "hpd3_ch6", "x_intro", "x_steps", "x_origin", "x_setup", "x_track", "x_rate", "x_energy", "x_spectrum", "x_depth",
        "x_timing", "x_compare", "x_effect", "x_check", "hpd3_ch7", "s_flow", "s_design", "s_know", "s_assume", "s_end"]),
]}

__all__ = ["SCENES", "VIDEOS"]
