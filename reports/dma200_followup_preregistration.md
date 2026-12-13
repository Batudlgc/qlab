# Pre-registration 2: the no-higher-lows variant on the closed holdout

**13 December 2026 · Batu Dallıağaç · committed before the holdout (July 2016 onward) was opened**

## Status of this hypothesis, stated first

This variant was **chosen after seeing the development results** of `reports/dma200_preregistration.md` (note 09). It was the best of 12 pre-registered variants there. Its development numbers are therefore biased upward by selection and are not evidence. The only evidence this test can produce comes from data that played no part in choosing it: the Nasdaq Composite holdout, 1 July 2016 to the last available close, which has not been opened by any script.

The original primary rule failed and its holdout test will never be run. This is a new hypothesis, not a second chance for the old one.

## The variant

Identical to note 09 except the entry filter:

- **Entry:** flat, and the last **3** closes each above their own 200-day average. No higher-lows condition.
- **Exit:** a close below the most recent known swing low, swing window **k = 10** (lower than the 10 closes on each side, known 10 days later).
- Next-close execution, 5 bps per switch, cash earns 0. Same code (`research/17_dma200_rule.py`), no change to any definition.

One variant, no grid. Nothing in this test can be tuned.

## Data

Nasdaq Composite (FRED `NASDAQCOM`), the same file as the development run. Holdout: **1 July 2016 – last close**. The 200-day average and swing lows are computed on the full series so the holdout starts with valid signals; no return before 1 July 2016 is counted.

## Pass bar (fixed now)

The variant passes only if **all three** hold on the holdout:
1. Net Sharpe above buy and hold, and deflated Sharpe above 0.5 with **13 trials** (the 12 of the first test plus this one).
2. Maximum drawdown at least 30% smaller than buy and hold's.
3. Net Sharpe above the 95th percentile of its random-timing control (1,000 draws, same construction as note 09).

## Robustness reports (no selection)

- The same variant over **1 July 2016 – last close** on the S&P 500, DAX, Nikkei 225 and FTSE 100, each with its own random-timing control.
- Holdout split into 2016–2019 and 2020 onward.

## What I expect, written before the data

The holdout is a long bull market with sharp but short crashes (2018, 2020, 2022). Trend rules usually lag in such periods. My expectation is that the variant cuts drawdowns and **fails check 1 or 3**. If it passes all three, it is the first piece of evidence in qlab for a timing rule, and it still rests on one decade of one index.

## Residual risks

All of note 09's, plus one more: I have seen the general shape of 2016–2026 as a market participant (the 2020 crash, the 2022 bear market). The rule's parameters were not chosen with that period, but my sense of what "works" was formed while living through it.

## Script

`research/18_dma200_followup.py` runs exactly this, prints the tables and logs the result to `reports/research_log.jsonl`. It has no options that change the rule.

## Changelog

- 13 Dec 2026: holdout run on Batu's Mac (commit adc9728): passes all three checks on the Nasdaq, fails on the four other markets. Write-up: `reports/note_10_holdout.md`.
