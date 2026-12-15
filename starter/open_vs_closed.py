"""CP2 · Vòng hở (Open-Loop) so với Vòng kín (Closed-Loop) và hiện tượng đảo ngược bảng xếp hạng."""
from __future__ import annotations

import numpy as np


def closed_loop_score(episode: dict) -> float:
    """Tính điểm lái vòng kín của một lượt chạy theo quy tắc tiến độ nhân hệ số phạt.

    Công thức:
        - Nếu `episode["collided"]` là True: điểm bằng `0.0` (nhân hệ số 0, tuyệt đối không chỉ trừ điểm!).
        - Ngược lại:
          `score = progress * (0.7 ** stop_line_violations) * (0.8 ** near_misses) * (0.9 ** hard_brakes)`
          với `progress` trong [0, 1].

    Ví dụ: hoàn thành 90% lộ trình (`progress = 0.90`), vượt vạch dừng 1 lần (`stop_line_violations = 1`),
    không suýt va, không phanh gắt, không va chạm -> `0.90 * 0.7 = 0.63`.
    """
    prog = float(np.clip(episode.get("progress", 0.0), 0.0, 1.0))
    stop_v = int(episode.get("stop_line_violations", 0))
    near_m = int(episode.get("near_misses", 0))
    hard_b = int(episode.get("hard_brakes", 0))
    penalty = (0.7 ** stop_v) * (0.8 ** near_m) * (0.9 ** hard_b)
    raw = prog * penalty
    return 0.0 if bool(episode.get("collided", False)) else float(raw)


def open_loop_ade(pred_trajs: np.ndarray, gt_trajs: np.ndarray) -> float:
    """Tính sai số dịch chuyển trung bình vòng hở (L2 / ADE) qua N cửa sổ và H mốc thời gian (1, 2, 3 s).

    Với quỹ đạo dọc 1 chiều (N, H), khoảng cách L2 tại mỗi mốc h chính là `|pred[i, h] - gt[i, h]|`
    (nếu đầu vào 2 chiều (N, H, 2) thì là chuẩn Euclid dọc trục cuối). Hàm hỗ trợ cả (N, H) và (N, H, D).
    """
    diff = np.asarray(pred_trajs, dtype=float) - np.asarray(gt_trajs, dtype=float)
    dist = np.linalg.norm(diff, axis=-1) if diff.ndim == 3 else np.abs(diff)
    return float(dist.mean())


def _average_ranks(values: np.ndarray) -> np.ndarray:
    """Gán hạng 1..K theo giá trị tăng dần (xử lý giá trị trùng bằng hạng trung bình)."""
    n = len(values)
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(n, dtype=float)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(values[order[j + 1]] - values[order[i]]) <= 1e-12:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        ranks[order[i : j + 1]] = avg_r
        i = j + 1
    return ranks


def rank_reversal_summary(
    open_loop_l2: dict[str, float],
    closed_loop_scores: dict[str, float],
) -> dict:
    """Đối chiếu bảng xếp hạng vòng hở (L2 nhỏ nhất = hạng 1) với vòng kín (điểm lớn nhất = hạng 1).

    Trả về dict:
        - "open_loop_ranking"   : danh sách tên planner từ tốt nhất đến tệ nhất theo vòng hở (L2 tăng dần).
        - "closed_loop_ranking" : danh sách tên planner từ tốt nhất đến tệ nhất theo vòng kín (score giảm dần).
        - "open_loop_winner"    : phần tử đầu của open_loop_ranking.
        - "closed_loop_winner"  : phần tử đầu của closed_loop_ranking.
        - "winner_reversed"     : bool (`open_loop_winner != closed_loop_winner`).
        - "spearman_goodness_corr" : tương quan hạng Spearman trong [-1, 1] giữa độ tốt vòng hở (hạng 1 tốt nhất)
                                     và độ tốt vòng kín (hạng 1 tốt nhất). Giá trị âm hoặc gần 0 cho thấy hai bảng lệch nhau!
    """
    names = [n for n in open_loop_l2 if n in closed_loop_scores]
    l2 = np.array([open_loop_l2[n] for n in names], dtype=float)
    score = np.array([closed_loop_scores[n] for n in names], dtype=float)
    open_rank = [names[i] for i in np.argsort(l2, kind="mergesort")]
    closed_rank = [names[i] for i in np.argsort(-score, kind="mergesort")]
    ra, rb = _average_ranks(l2), _average_ranks(-score)
    ra, rb = ra - ra.mean(), rb - rb.mean()
    denom = float(np.sqrt((ra ** 2).sum() * (rb ** 2).sum()))
    return {
        "open_loop_ranking": open_rank,
        "closed_loop_ranking": closed_rank,
        "open_loop_winner": open_rank[0],
        "closed_loop_winner": closed_rank[0],
        "winner_reversed": open_rank[0] != closed_rank[0],
        "spearman_goodness_corr": float((ra * rb).sum() / denom) if denom > 0 else 0.0,
    }
