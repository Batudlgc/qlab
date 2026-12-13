"""Pre-registration 2: the no-higher-lows variant (N=3, k=10) on the closed holdout.

Rules and pass bar: reports/dma200_followup_preregistration.md. The variant was chosen
after note 09's development results; only this holdout can count as evidence.

    python3 research/18_dma200_followup.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from qlab import research_log, validation  # noqa: E402

_spec = importlib.util.spec_from_file_location("dma", ROOT / "research" / "17_dma200_rule.py")
dma = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dma)

VARIANT = (3, False, 10)
HOLDOUT_START = "2016-07-01"
N_TRIALS = 13


def run(close: pd.Series, start: str, end: str | None, rng: np.random.Generator) -> dict:
    dec = dma.decisions(close, *VARIANT)
    net = dma.net_returns(close, dec).loc[start:end]
    held = dec.shift(1).fillna(0.0).shift(1).fillna(0.0).loc[start:end]
    bh = close.pct_change().fillna(0.0).loc[start:end]
    ctrl = dma.random_control(bh, held, rng)
    years = len(net) / 252
    return {
        "from": str(net.index[0].date()), "to": str(net.index[-1].date()),
        "sharpe": validation.sharpe(net), "cagr": float((1 + net).prod() ** (1 / years) - 1),
        "maxdd": dma.max_drawdown(net), "in_mkt": float(held.mean()), "trades": int((held.diff() == 1).sum()),
        "bh_sharpe": validation.sharpe(bh), "bh_cagr": float((1 + bh).prod() ** (1 / years) - 1),
        "bh_maxdd": dma.max_drawdown(bh), "ctrl_p95": float(np.percentile(ctrl, 95)),
        "ctrl_mean": float(ctrl.mean()), "dsr": validation.deflated_sharpe(net, N_TRIALS), "_net": net,
    }


def show(name: str, r: dict) -> None:
    print(f"  {name:11s} {r['from']}..{r['to']}  rule sharpe {r['sharpe']:.3f} cagr {r['cagr']:.2%} maxdd {r['maxdd']:.1%}"
          f" in_mkt {r['in_mkt']:.0%} trades {r['trades']} | buy&hold sharpe {r['bh_sharpe']:.3f}"
          f" cagr {r['bh_cagr']:.2%} maxdd {r['bh_maxdd']:.1%} | control p95 {r['ctrl_p95']:.3f} mean {r['ctrl_mean']:.3f}")


def main() -> None:
    rng = np.random.default_rng(dma.SEED)
    close = dma.load()
    r = run(close, HOLDOUT_START, None, rng)
    print(f"== holdout, Nasdaq Composite, variant N={VARIANT[0]} higher_lows={VARIANT[1]} k={VARIANT[2]}")
    show("Nasdaq", r)
    print(f"  deflated Sharpe ({N_TRIALS} trials): {r['dsr']:.3f}")
    checks = {
        "1 sharpe > buy&hold and DSR > 0.5": bool(r["sharpe"] > r["bh_sharpe"] and r["dsr"] > 0.5),
        "2 maxdd at least 30% smaller": bool(abs(r["maxdd"]) <= 0.7 * abs(r["bh_maxdd"])),
        "3 beats random-timing p95": bool(r["sharpe"] > r["ctrl_p95"]),
    }
    for name, ok in checks.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = all(checks.values())
    print("VARIANT " + ("PASSES" if passed else "FAILS") + " (holdout)")

    print("\nholdout split (no selection):")
    for a, b in [(HOLDOUT_START, "2019-12-31"), ("2020-01-01", None)]:
        show("Nasdaq", run(close, a, b, rng))

    print("\nother markets, same variant, same holdout window (no selection):")
    for name, ticker in dma.REPLICATION.items():
        cache = ROOT / "data" / "cache" / f"repl_{ticker.strip('^')}.csv"
        raw = pd.read_csv(cache, index_col=0).iloc[:, 0]
        c = pd.to_numeric(raw, errors="coerce").dropna()
        c.index = pd.to_datetime(c.index)
        show(name, run(c, HOLDOUT_START, None, rng))

    research_log.record(
        "dma200_followup_holdout N3 HL0 k10",
        {"N": 3, "higher_lows": False, "k": 10},
        {k: v for k, v in r.items() if not k.startswith("_") and k not in ("from", "to")},
        notes=f"pre-registration 2, holdout {r['from']}..{r['to']}, NASDAQCOM, chosen after dev results; passed={passed}",
    )


if __name__ == "__main__":
    main()
