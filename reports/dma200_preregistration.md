# Pre-registration: my own "wait for the trend to turn" rule on the Nasdaq Composite

**12 December 2026 · Batu Dallıağaç · committed before any price of this test was downloaded**

## Why this test

On 16 November 2026 I wrote on my blog ("How do you know it's the dip?") that I don't buy dips. I wait for at least three consecutive closes above the 200-day moving average and for higher lows, and I accept paying for being late. That post states a rule but gives no evidence. This note tests my own rule with the discipline of notes 01 and 08: rules, variants, controls and the pass bar are fixed in this commit, before any return is computed. Later decisions go in the changelog with their date and what had been seen.

**What was already known.** For the blog post I looked at the Nasdaq Composite from about October to 16 November 2026. That stretch is inside the holdout. No earlier history was examined for this rule.

## Data

- **Series:** Nasdaq Composite daily close, FRED `NASDAQCOM`, the source of the blog post. Price index without dividends. Missing values (holidays) are dropped.
- **Cash:** earns 0. A T-bill leg would favour the rule slightly; leaving it out makes the test harder for the rule, not easier.

| Period | Dates | Use |
|---|---|---|
| Warm-up | first date – 199th close | 200-day average only |
| Development | 200th close – 31 Dec 2015 | evaluate all 12 variants |
| Embargo | 1 Jan 2016 – 30 Jun 2016 | discarded |
| **Holdout** | **1 Jul 2016 – last close** | evaluated **once**, only if the primary variant passes |

Development contains 1987, the dot-com crash and 2008; the holdout contains 2018, the 2020 crash, 2022 and the 2026 drawdown.

## Definitions

All signals use closes up to day *t*. A decision at the close of day *t* is executed at the close of day *t + 1* (FRED has closes only, so this is the pessimistic choice). The position earns the index return from that close on.

- **200-day average:** simple mean of the last 200 closes including day *t*.
- **Swing low (window *k*):** a close strictly lower than each of the *k* closes before it and the *k* closes after it. It becomes known *k* days after it happens and is never used earlier.
- **Entry, A:** flat, and the last *N* closes are each above their own 200-day average.
- **Entry, B (higher lows, optional):** the two most recent known swing lows are rising.
- **Exit:** long, and the close of day *t* is below the most recent known swing low. This is the mirror of the higher-lows entry: a lower low ends the trend.
- **Position:** 100% long or flat. No leverage, no shorting.
- **Costs:** 5 bps of traded value per switch, charged on the execution day.

## Pre-registered variants

*N* ∈ {1, 3, 5} × higher lows ∈ {off, on} × *k* ∈ {5, 10} = **12 variants**. All 12 are run on development and logged to `reports/research_log.jsonl`. The deflated Sharpe counts 12 trials and uses the dispersion of their Sharpe ratios.

**Primary variant, named in advance:** *N* = 3, higher lows on, *k* = 5. This is the blog's rule with the exit chosen on 12 December 2026.

## Controls

1. **Buy and hold** the index over the same days.
2. **Random timing:** for each variant, its in-market and out-of-market spells are shuffled into a random order (1,000 draws). This keeps the number of trades, the time in the market and the holding lengths, and removes only the timing. A variant without timing skill cannot beat the 95th percentile of its own control.

## Pass bar

The primary variant passes on development only if **all three** hold:
1. Net Sharpe above buy and hold, and deflated Sharpe (12 trials) above 0.5.
2. Maximum drawdown at least 30% smaller than buy and hold's.
3. Net Sharpe above the 95th percentile of its random-timing control.

If it fails, the note reports that and the holdout stays closed. If it passes, the holdout is evaluated once with the primary variant only.

**Expectation, written before the data:** the rule cuts drawdowns but gives up return; its Sharpe is close to buy and hold, and it does not clear the random-timing control. If so, "I accept paying for being late" is the honest summary, now with a price on it.

## Robustness reports (no selection)

These are reported whatever they show and are never used to choose or change a rule.

- **By decade:** the primary variant against buy and hold in each decade of development, to show whether any result comes from one episode.
- **Other markets:** the primary variant, unchanged, over the full history of the S&P 500, DAX, Nikkei 225 and FTSE 100 (Yahoo via `yfinance`), each with its own random-timing control. None of these played any part in choosing the rule.

## Safeguards against overfitting, and what they cannot rule out

In place: parameters and pass bar fixed in this commit before any data; all 12 variants reported and logged; deflated Sharpe over 12 trials; a timing control that keeps trade count and exposure; holdout opened at most once and only for the primary; next-close execution and costs on every switch; four markets the rule was never fitted to.

Not ruled out, stated so nobody has to find it:
1. **The rule itself came from experience.** I formed the "three closes above the 200-day average" habit by watching markets, so the idea is not independent of history. The pre-registration controls the tuning, not where the idea came from.
2. **The holdout is partly seen.** I looked at October–November 2026 for the blog post. It is a few weeks out of ten years, but it is not zero.
3. **The 200-day average is a famous rule.** Its popularity in the literature is itself a form of collective data mining across many researchers.
4. **One index path.** Development is a single history of one index; the other markets are correlated with it.

So no test can promise zero overfitting. What this design can promise is that nothing was tuned to the result.

## Script

`research/17_dma200_rule.py` downloads the series once to `data/cache/`, prints every table and the decade breakdown, runs the other markets with `--replicate`, and opens the holdout only with `--holdout`, which refuses to run unless the primary variant passed on development. Before any real data was used, the script was checked on synthetic prices: on driftless noise every variant loses (no built-in edge), and on drifting noise the primary fails all three checks, as a rule without information should.

## Changelog

- 12 Dec 2026: exit rule chosen by me (close below the last known swing low) from five options, before any data was downloaded.
- 13 Dec 2026: development run on my Mac (output `reports/output/17_dma200_rule.txt`, log commit 3a08087). Primary fails checks 1 and 3; holdout stays closed. Result in note 09.
