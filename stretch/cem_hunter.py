"""ST2: CEM săn va chạm / min_ttc<0.4 s của PercMLP_plus, ngân sách 120 lượt run_episode, so với Monte Carlo đều."""
import json, sys
from pathlib import Path
import numpy as np

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB))
import run
from lib import sim
from lib.io import load_pack
from starter.scenarios import min_ttc

BUDGET, ROUNDS, TTC_THR = 120, 6, 0.4
# shortcut: t_cut/v_lead/gap_rear cố định ở trung vị của 60 kịch bản; chỉ 3 trục đề yêu cầu thay đổi.
S = load_pack(run.MY_DATA).scenarios
FIXED = {k: float(np.median(S[k])) for k in ("t_cut", "v_lead", "gap_rear")}
CALLS = [0]


def evaluate(x):
    """x=(v_init,gap_cut,extra_delay_s) -> (hit, min_ttc). Mỗi lần gọi tính 1 ngân sách."""
    CALLS[0] += 1
    r = sim.run_episode("PercMLP_plus", {**FIXED, "v_init": x[0], "gap_cut": x[1]}, extra_delay_s=x[2])
    t = min_ttc(r["gaps_m"], r["ego_speeds"], r["lead_speeds"])
    return bool(r["collided"] or t < TTC_THR), t


def cem(lo, hi, seed):
    rng = np.random.default_rng(seed)
    mu, sd = (lo + hi) / 2, (hi - lo) / 2
    n, elite = BUDGET // ROUNDS, 4
    hits, first, done = 0, None, 0
    for _ in range(ROUNDS):
        X = np.clip(rng.normal(mu, sd, (n, 3)), lo, hi)
        res = [evaluate(x) for x in X]
        for j, (h, _) in enumerate(res):
            if h and first is None:
                first = done + j + 1
        done += n
        hits += sum(h for h, _ in res)
        idx = np.argsort([t for _, t in res])[:elite]  # score = min_ttc nhỏ nhất
        mu, sd = X[idx].mean(0), X[idx].std(0) + 1e-3 * (hi - lo)
    return hits, first


def mc(lo, hi, seed):
    rng = np.random.default_rng(seed)
    hits, first = 0, None
    for k in range(BUDGET):
        h, _ = evaluate(rng.uniform(lo, hi))
        if h:
            hits += 1
            first = first or k + 1
    return hits, first


def study(name, lo, hi, seeds=20):
    lo, hi = np.array(lo), np.array(hi)
    r = {}
    for m, f in (("CEM", cem), ("MC", mc)):
        CALLS[0] = 0
        out = [f(lo, hi, s) for s in range(seeds)]
        assert CALLS[0] == seeds * BUDGET  # đúng 120 lượt mỗi lần chạy
        h = np.array([o[0] for o in out])
        fs = [o[1] for o in out if o[1]]
        r[m] = {"hit_rate": float(h.mean() / BUDGET), "runs_with_hit": len(fs),
                "mean_first_hit_call": float(np.mean(fs)) if fs else None}
    print(name, json.dumps(r))
    return r


if __name__ == "__main__":
    res = {
        # miền rộng hơn dữ liệu (gap 2.55–3.33, v 1.56–1.94) để có cơ hội thấy lỗi hiếm
        "delay_0-0.2": study("delay 0-0.2", [1.5, 0.8, 0.0], [2.0, 3.4, 0.2]),
        "delay_0.4-0.8": study("delay 0.4-0.8", [1.5, 0.8, 0.4], [2.0, 3.4, 0.8]),
    }
    (LAB / "stretch" / "st2_result.json").write_text(json.dumps(res, indent=2))
