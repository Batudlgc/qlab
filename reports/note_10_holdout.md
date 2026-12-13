# Research Note 10 — The Variant Passed on the Nasdaq, and Nowhere Else

**December 2026 · Batu Dallıağaç**

## Summary

Note 09 found that my own 200-day rule fails, and that a variant without the higher-lows filter (3 closes above the 200-day average, exit below the last 10-day swing low) looked better in development. Because that variant was picked after seeing 12 results, its development numbers proved nothing. I pre-registered it as a new hypothesis (`reports/dma200_followup_preregistration.md`, PR #13) and ran it once on the Nasdaq holdout, July 2016 to December 2026, which no script had opened before.

**Result: it passes all three pre-registered checks on the Nasdaq, and fails on all four other markets.** My written expectation was that it would fail check 1 or 3. That expectation was wrong for the Nasdaq.

## Holdout result (Nasdaq Composite, 1 Jul 2016 – 11 Dec 2026)

<!-- source: reports/output/18_dma200_followup.txt (live data, not re-checked) -->

| | Sharpe | CAGR | Max DD | In market | Trades |
|---|---|---|---|---|---|
| Buy and hold | 0.796 | 16.40% | −36.4% | 100% | — |
| **Variant N=3, no higher lows, k=10** | **1.072** | **16.25%** | **−20.7%** | 80% | 48 |
| Random-timing control (p95 / mean) | 0.926 / 0.698 | | | | |

Deflated Sharpe with 13 trials: 0.957. Checks: (1) Sharpe above buy and hold and DSR above 0.5, **pass**; (2) drawdown at least 30% smaller (43% smaller), **pass**; (3) above the random-timing 95th percentile, **pass**.

This is the first timing rule in qlab to pass a pre-registered out-of-sample test.

## Why this is still weak evidence

**1. The gain is risk, not return.** The variant earned the same annual return as holding (16.25% vs 16.40%) with a drawdown about 16 points smaller. Its higher Sharpe comes from lower volatility while in cash, not from extra profit.

**2. Most of the evidence is one bear market.** Split without selection:

| Period | Rule Sharpe | Buy and hold | Control p95 | Trades |
|---|---|---|---|---|
| 2016–2019 | 1.451 | 1.219 | 1.430 | 7 |
| 2020–2026 | 0.936 | 0.686 | 0.898 | 41 |

In 2016–2019 it cleared the random control by 0.02 on 7 trades, which is noise. The pass rests mainly on 2020 onward, and in practice on stepping aside in 2022.

**3. It does not travel.** Same variant, same window, no changes:

| Market | Rule Sharpe | Buy and hold | Control p95 | Rule CAGR | Buy and hold CAGR |
|---|---|---|---|---|---|
| S&P 500 | 0.768 | 0.737 | 0.874 | 8.72% | 12.35% |
| DAX | 0.451 | 0.597 | 0.752 | 4.96% | 9.56% |
| Nikkei 225 | 0.179 | 0.712 | 0.791 | 1.61% | 13.78% |
| FTSE 100 | −0.085 | 0.404 | 0.579 | −1.36% | 4.95% |

None of the four beats its random control. On the S&P it edges holding on Sharpe but gives up 3.6 points a year; on the Nikkei and FTSE it destroys most of the return. A real timing effect should not exist on exactly one index. The more likely reading is that the Nasdaq's strong trend and deep 2022 drawdown in this decade suit trend-following, and the variant inherited that.

**4. Selection history.** The variant was the best of 12 in development. The deflated Sharpe counts that, but the holdout is a single decade of a single index, and the residual risks in both pre-registrations still apply.

## What I conclude

- My original rule (with higher lows) has no evidence behind it. That stays the main finding of note 09.
- The simpler variant is a defensible **drawdown filter for the Nasdaq**, not an edge: same return, smaller crashes, in one decade. It is not evidence for trend timing in equities in general.
- The holdout is now spent. Any further variant tested on 2016–2026 would be selection again. The only clean next test is new data: the variant's signals are tracked forward from 14 December 2026 without any change, and checked once a year.
