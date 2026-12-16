"""ST1: so sánh độ rộng CI 95 % của episode-bootstrap (giả định độc lập) và scene-cluster bootstrap."""
import json, sys
from pathlib import Path
import numpy as np

LAB = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(LAB))
import run
from lib import sim
from lib.io import load_pack
from starter import diagnosis


def episode_bootstrap_ci(x, n_boot=2000, seed=0, alpha=0.05):
    """Resample từng episode độc lập (bỏ qua cụm)."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    m = rng.choice(x, size=(n_boot, len(x)), replace=True).mean(axis=1)
    return float(np.percentile(m, 100 * alpha / 2)), float(np.percentile(m, 100 * (1 - alpha / 2)))


def main():
    S = load_pack(run.MY_DATA).scenarios
    cid = S["cluster_id"]
    assert len(cid) == 60 and len(np.unique(cid)) == 15
    sc = [{k: float(S[k][i]) for k in ("v_init", "t_cut", "gap_cut", "v_lead", "gap_rear")} for i in range(60)]
    runs = {
        "v1(SafeRule)": ("SafeRule", "v1"),
        "v2_monolith(PercMLP)": ("PercMLP", "v2"),
        "v2_patched(PercMLP_plus)": ("PercMLP_plus", "v2_patched"),
    }
    out = {}
    for name, (pl, tag) in runs.items():
        ok = np.array([sim.run_episode(pl, sc[i], det_detect_delay_s=float(S[f"{tag}_delay"][i]),
                                       det_missed=bool(S[f"{tag}_missed"][i]))["success"] for i in range(60)], float)
        e = episode_bootstrap_ci(ok, seed=1)
        c = diagnosis.scene_cluster_bootstrap_ci(ok, cid, n_boot=2000, seed=1)
        out[name] = {"p": float(ok.mean()), "episode_ci": e, "cluster_ci": c,
                     "episode_width": e[1] - e[0], "cluster_width": c[1] - c[0]}
        # Hệ quả kỳ vọng: cụm tương quan -> CI cụm không hẹp hơn đáng kể; kiểm lỏng, không ép.
        assert 0 <= e[0] <= e[1] <= 1 and 0 <= c[0] <= c[1] <= 1
        print(f"{name:26s} p={ok.mean():.3f} episode [{e[0]:.3f},{e[1]:.3f}] w={e[1]-e[0]:.3f} | "
              f"cluster [{c[0]:.3f},{c[1]:.3f}] w={c[1]-c[0]:.3f}")
    # shortcut: ghi vào stretch/, không động vào results/ (do run.py sinh).
    (LAB / "stretch" / "st1_result.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
