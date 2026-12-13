"""My own 200-day-average entry rule on the Nasdaq Composite, pre-registered.

Rules, variants, controls and pass bar: reports/dma200_preregistration.md.
Development only by default. `--holdout` opens the holdout once, and only if the
primary variant passed on development.

    python3 research/17_dma200_rule.py
    python3 research/17_dma200_rule.py --replicate
    python3 research/17_dma200_rule.py --holdout
"""
from __future__ import annotations

import argparse
import io
import itertools
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from qlab import research_log, validation  # noqa: E402

FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQCOM"
CACHE = ROOT / "data" / "cache" / "nasdaqcom.csv"
DEV_END, EMB_END = "2015-12-31", "2016-06-30"
COST = 0.0005
VARIANTS = list(itertools.product([1, 3, 5], [False, True], [5, 10]))
PRIMARY = (3, True, 5)
N_DRAWS = 1000
SEED = 20261212


def load(path: Path | None = None) -> pd.Series:
    path = path or CACHE
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(FRED, timeout=60) as resp:
            path.write_bytes(resp.read())
    df = pd.read_csv(path)
    df.columns = ["date", "close"]
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    s = df.dropna().set_index(pd.to_datetime(df.dropna()["date"]))["close"].astype(float)
    return s.sort_index()


def known_swing_lows(close: np.ndarray, k: int) -> np.ndarray:
    """At each day t: values of the last two swing lows known by t (nan if none)."""
    n = len(close)
    last = np.full(n, np.nan)
    prev = np.full(n, np.nan)
    a = b = np.nan
    for t in range(n):
        i = t - k  # a swing low at i is confirmed on day i + k
        if i - k >= 0:
            window = np.r_[close[i - k:i], close[i + 1:i + k + 1]]
            if close[i] < window.min():
                b, a = a, close[i]
        last[t], prev[t] = a, b
    return np.vstack([last, prev])


def decisions(close: pd.Series, n_above: int, higher_lows: bool, k: int) -> pd.Series:
    c = close.to_numpy()
    sma = close.rolling(200).mean().to_numpy()
    above = c > sma
    lows = known_swing_lows(c, k)
    pos = np.zeros(len(c))
    inside = False
    for t in range(len(c)):
        if np.isnan(sma[t]):
            continue
        if inside:
            if not np.isnan(lows[0, t]) and c[t] < lows[0, t]:
                inside = False
        else:
            ok = t >= n_above - 1 and above[t - n_above + 1:t + 1].all()
            if ok and higher_lows:
                ok = not np.isnan(lows[1, t]) and lows[0, t] > lows[1, t]
            if ok:
                inside = True
        pos[t] = 1.0 if inside else 0.0
    return pd.Series(pos, index=close.index)


def net_returns(close: pd.Series, decided: pd.Series) -> pd.Series:
    r = close.pct_change().fillna(0.0)
    held = decided.shift(1).fillna(0.0)          # executed at the next close
    gross = held.shift(1).fillna(0.0) * r         # earns from that close on
    switches = held.diff().abs().fillna(0.0)
    return gross - switches * COST


def max_drawdown(r: pd.Series) -> float:
    eq = (1 + r).cumprod()
    return float((eq / eq.cummax() - 1).min())


def spells(held: np.ndarray) -> tuple[list[int], list[int], float]:
    runs, vals = [], []
    for v, g in itertools.groupby(held):
        runs.append(len(list(g)))
        vals.append(v)
    ins = [n for n, v in zip(runs, vals) if v == 1]
    outs = [n for n, v in zip(runs, vals) if v == 0]
    return ins, outs, vals[0] if vals else 0.0


def random_control(r: pd.Series, held: pd.Series, rng: np.random.Generator) -> np.ndarray:
    ins, outs, first = spells(held.to_numpy())
    srs = np.empty(N_DRAWS)
    rv = r.to_numpy()
    for d in range(N_DRAWS):
        a, b = list(rng.permutation(ins)), list(rng.permutation(outs))
        seq, take_in = [], first == 1
        while a or b:
            src = a if (take_in and a) or not b else b
            seq.extend([1.0 if src is a else 0.0] * src.pop())
            take_in = not take_in
        h = np.array(seq[:len(rv)])
        sw = np.abs(np.diff(h, prepend=h[0]))
        srs[d] = validation.sharpe(pd.Series(np.r_[0.0, h[:-1]] * rv - sw * COST))
    return srs


def evaluate(close: pd.Series, start: str | None, end: str | None, log: bool, label: str):
    rng = np.random.default_rng(SEED)
    rows = []
    for n_above, hl, k in VARIANTS:
        dec = decisions(close, n_above, hl, k)
        net = net_returns(close, dec)
        r = close.pct_change().fillna(0.0)
        held = dec.shift(1).fillna(0.0).shift(1).fillna(0.0)
        sl = slice(start, end)
        net_s, r_s, held_s = net.loc[sl], r.loc[sl], held.loc[sl]
        ctrl = random_control(r_s, held_s, rng)
        rows.append({
            "N": n_above, "HL": hl, "k": k,
            "sharpe": validation.sharpe(net_s), "cagr": float((1 + net_s).prod() ** (252 / len(net_s)) - 1),
            "maxdd": max_drawdown(net_s), "in_mkt": float(held_s.mean()),
            "trades": int((held_s.diff() == 1).sum()),
            "ctrl_p95": float(np.percentile(ctrl, 95)), "ctrl_mean": float(ctrl.mean()),
            "_net": net_s,
        })
    bh = close.pct_change().fillna(0.0).loc[slice(start, end)]
    per_period_sr = [row["_net"].mean() / row["_net"].std() for row in rows]
    sr_std = float(np.std(per_period_sr, ddof=1))
    for row in rows:
        row["dsr"] = validation.deflated_sharpe(row["_net"], len(VARIANTS), trial_sr_std=sr_std)
    table = pd.DataFrame([{k: v for k, v in row.items() if k != "_net"} for row in rows])
    bh_sr, bh_dd = validation.sharpe(bh), max_drawdown(bh)
    bh_cagr = float((1 + bh).prod() ** (252 / len(bh)) - 1)
    print(f"\n== {label}: {bh.index[0].date()} .. {bh.index[-1].date()} ({len(bh)} days)")
    print(f"buy and hold: sharpe {bh_sr:.3f}  cagr {bh_cagr:.2%}  maxdd {bh_dd:.1%}")
    with pd.option_context("display.width", 140, "display.float_format", "{:.3f}".format):
        print(table.to_string(index=False))
    p = table[(table.N == PRIMARY[0]) & (table.HL == PRIMARY[1]) & (table.k == PRIMARY[2])].iloc[0]
    checks = {
        "1 sharpe > buy&hold and DSR > 0.5": bool(p.sharpe > bh_sr and p.dsr > 0.5),
        "2 maxdd at least 30% smaller": bool(abs(p.maxdd) <= 0.7 * abs(bh_dd)),
        "3 beats random-timing p95": bool(p.sharpe > p.ctrl_p95),
    }
    print(f"\nprimary N={PRIMARY[0]} HL={PRIMARY[1]} k={PRIMARY[2]}:")
    for name, ok in checks.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    passed = all(checks.values())
    print("PRIMARY " + ("PASSES" if passed else "FAILS") + f" ({label})")
    if log:
        for _, row in table.iterrows():
            research_log.record(
                f"dma200_{label} N{row.N} HL{int(row.HL)} k{row.k}",
                {"N": int(row.N), "higher_lows": bool(row.HL), "k": int(row.k)},
                {c: row[c] for c in ["sharpe", "cagr", "maxdd", "in_mkt", "trades", "dsr", "ctrl_p95", "ctrl_mean"]},
                notes=f"{label}, NASDAQCOM, net of 5 bps per switch; buy&hold sharpe {bh_sr:.3f} maxdd {bh_dd:.3f}",
            )
    return passed


REPLICATION = {"S&P 500": "^GSPC", "DAX": "^GDAXI", "Nikkei 225": "^N225", "FTSE 100": "^FTSE"}


def by_decade(close: pd.Series, start: str, end: str) -> None:
    net = net_returns(close, decisions(close, *PRIMARY)).loc[start:end]
    bh = close.pct_change().fillna(0.0).loc[start:end]
    print("\nprimary by decade (stability, no selection):")
    for dec, idx in net.groupby((net.index.year // 10) * 10).groups.items():
        print(f"  {dec}s  rule sharpe {validation.sharpe(net.loc[idx]):6.3f}  maxdd {max_drawdown(net.loc[idx]):7.1%}"
              f"   buy&hold sharpe {validation.sharpe(bh.loc[idx]):6.3f}  maxdd {max_drawdown(bh.loc[idx]):7.1%}")


def replicate() -> None:
    """Primary variant, unchanged, on other markets that played no part in choosing it."""
    import yfinance as yf
    print("\n== replication: primary variant only, full history, no re-tuning")
    rng = np.random.default_rng(SEED)
    for name, ticker in REPLICATION.items():
        cache = ROOT / "data" / "cache" / f"repl_{ticker.strip('^')}.csv"
        if cache.exists():
            close = pd.read_csv(cache, index_col=0, parse_dates=True).iloc[:, 0]
        else:
            df = yf.download(ticker, period="max", interval="1d", auto_adjust=False, progress=False)
            close = df["Close"].squeeze().dropna()
            cache.parent.mkdir(parents=True, exist_ok=True)
            close.to_csv(cache)
        close = close.astype(float)
        net = net_returns(close, decisions(close, *PRIMARY)).iloc[200:]
        held = decisions(close, *PRIMARY).shift(1).fillna(0.0).shift(1).fillna(0.0).iloc[200:]
        bh = close.pct_change().fillna(0.0).iloc[200:]
        ctrl = random_control(bh, held, rng)
        print(f"  {name:11s} {bh.index[0].date()}..{bh.index[-1].date()}  rule sharpe {validation.sharpe(net):.3f}"
              f" maxdd {max_drawdown(net):.1%} | buy&hold sharpe {validation.sharpe(bh):.3f} maxdd {max_drawdown(bh):.1%}"
              f" | control p95 {np.percentile(ctrl, 95):.3f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", action="store_true")
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--no-log", action="store_true")
    ap.add_argument("--replicate", action="store_true", help="primary variant on S&P 500, DAX, Nikkei, FTSE")
    args = ap.parse_args()
    close = load(args.csv)
    first_eval = close.index[199]
    passed = evaluate(close, str(first_eval.date()), DEV_END, not args.no_log, "development")
    by_decade(close, str(first_eval.date()), DEV_END)
    if args.replicate:
        replicate()
    if args.holdout:
        if not passed:
            sys.exit("holdout stays closed: the primary variant failed on development")
        evaluate(close, "2016-07-01", None, not args.no_log, "holdout")


if __name__ == "__main__":
    main()
