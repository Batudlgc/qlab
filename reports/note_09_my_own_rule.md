# Research Note 09 — I Tested My Own Buy Rule, and It Has No Timing Skill

**December 2026 · Batu Dallıağaç**

## Summary

In November I wrote on my blog that I don't buy dips: I wait for three consecutive closes above the 200-day moving average and for higher lows. This note tests that rule, with an exit chosen before any data (a close below the last known swing low), under a pre-registration committed before any price was downloaded (`reports/dma200_preregistration.md`, commit 75c975e).

**Result: the primary rule fails, and the holdout stays closed.** On the Nasdaq Composite from 1971 to 2015 it cut the maximum drawdown from 77.9% to 53.4%, but it earned 4.0% a year against 9.2% for holding the index, and its Sharpe of 0.407 is below both buy and hold (0.540) and the 95th percentile of a control that keeps its trades and exposure but randomises the timing (0.521). On four other markets the same rule, unchanged, never beats holding.

This was the expectation written in the pre-registration: the rule buys smaller drawdowns with return, and its timing is indistinguishable from luck.

## The rule

- **Entry:** flat, the last 3 closes each above their own 200-day average, and the two most recent known swing lows rising.
- **Exit:** a close below the most recent known swing low (window 5 days: lower than the 5 closes on each side, known 5 days later).
- Next-close execution, 5 bps per switch, cash earns nothing.

## Development results (Nasdaq Composite, 18 Nov 1971 – 31 Dec 2015)

<!-- source: reports/output/17_dma200_rule.txt (live data, not re-checked) -->

| Variant | Sharpe | CAGR | Max DD | In market | Random p95 |
|---|---|---|---|---|---|
| Buy and hold | 0.540 | 9.2% | −77.9% | 100% | — |
| **Primary: N=3, higher lows, k=5** | **0.407** | **4.0%** | **−53.4%** | 48% | 0.521 |
| Best of 12: N=3, no higher lows, k=10 | 0.718 | 8.7% | −49.7% | 67% | 0.589 |
| Worst of 12: N=1, higher lows, k=5 | 0.344 | 3.3% | −56.4% | 49% | 0.534 |

All 12 variants are in the output file and in `reports/research_log.jsonl`. Pass bar for the primary: (1) Sharpe above buy and hold and deflated Sharpe above 0.5, **fail**; (2) drawdown at least 30% smaller, **pass**; (3) above the random-timing 95th percentile, **fail**.

## What the other numbers say

**The decade split shows one episode doing the work.** The rule beat holding only in the 2000s (Sharpe 0.08 vs −0.03, drawdown 53% vs 78%), when it stepped aside from the dot-com collapse. It lost money in the 1970s and gave up most of the 2010s.

**The other markets agree.** Unchanged, on full history:

| Market | Rule Sharpe | Buy and hold Sharpe | Rule max DD | Buy and hold max DD |
|---|---|---|---|---|
| S&P 500 (1928–) | 0.256 | 0.407 | −48.7% | −86.2% |
| DAX (1988–) | 0.292 | 0.468 | −39.7% | −72.7% |
| Nikkei 225 (1965–) | 0.371 | 0.416 | −40.6% | −81.9% |
| FTSE 100 (1984–) | −0.065 | 0.398 | −70.7% | −52.6% |

The drawdown cut is the one robust effect, on three of four markets. On the FTSE, a market that mostly moved sideways, the rule made things worse.

## The tempting result, and why it is not used

The variants **without** the higher-lows filter did better, and the best of them (N=3, k=10) beats both buy and hold and its random control in development. It would be easy to declare that the real rule. It is exactly the selection that note 01 warns about: the best of 12 tries, chosen after seeing all 12. Two things are honest to say:

1. Within the pre-registered grid, the higher-lows condition, the part of my rule I thought was the careful part, is what costs the most: every variant with it trails its twin without it at the same N and k.
2. Whether "no higher lows, k=10" is real can only be decided on data it has not seen. The 2016–2026 holdout is still closed. Testing that variant there would be a new pre-registered hypothesis with its own changelog entry, not a rescue of this one.

## Price of being late

My blog post said I accept paying for waiting until the trend turns. The price, measured: about 5 percentage points of annual return for a drawdown about 25 points smaller, with no evidence that the timing itself adds anything. For someone who would otherwise panic-sell at the bottom, that trade can still be rational. It is a risk choice, not an edge.

## Residual risks

As listed in the pre-registration: the idea came from my own market experience, I had seen October–November 2026 (inside the closed holdout), and the 200-day average is a heavily studied rule. None of them can make a failed test look better.
