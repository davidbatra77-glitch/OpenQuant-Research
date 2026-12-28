# Historical research verification

**Status:** Reproduced from the supplied cached inputs; not independently validated against a data vendor. No evidence of a durable trading edge.

## Provenance

- Source: existing user-supplied V10 research archive, containing 40 equities and SPY benchmark, legacy replay/check scripts and four result tables.
- Historical periods: 2015–2021 and 2022 through December 22, 2026, as recorded in the archive. The snapshot dates and exchange prices are not independently authenticated.
- Original archive SHA-256: `8c25e27246a24e9810029dc74fcde53b5e49d4658ed83c8e2528e5fdf024a985`.
- Replayed with Python, NumPy 2.3.5 and pandas 2.2.3. Original checks passed (opening gap, same-day stop, re-entry, horizon and signal-prefix checks).
- The four regenerated CSV files were compared to the original files with exact column names, row order, row counts, and matching values (floating tolerance rtol=1e-10, atol=1e-12).

| Table | Rows | Match |
|---|---:|---|
| events | 20,136 | Pass |
| trades | 11,326 | Pass |
| execution | 18 | Pass |
| timing | 40 | Pass |

Only aggregate execution and timing tables are redistributed. Cached price data and individual event/trade rows are withheld due to unknown redistribution rights. The aggregate outputs are historical research derived from that archive; verify the grant of rights for derived data before publishing.

## Key finding — 2022 through archived cutoff

63-session stopped trades, 5 bps transaction cost per side, equal notional per trade; **not** portfolio returns.

| Entry logic | Trades | Mean net return | Median net return | Win rate | Profit factor |
|---|---:|---:|---:|---:|---:|
| Plain MACD | 1,029 | 1.587% | -4.145% | 31.10% | 1.387 |
| V10 | 437 | 0.590% | -4.596% | 29.29% | 1.146 |
| V8 entries | 1,060 | 1.342% | -4.192% | 30.19% | 1.325 |
| V10, downside filter off | 500 | 1.038% | -4.806% | 29.40% | 1.225 |
| V10, weekly filter off | 719 | 0.776% | -4.815% | 28.79% | 1.185 |

For the separate unstopped 63-session event study, V10 had 284 events, +1.608% mean net return, -1.665 percentage points mean excess over matched dates, and 47.18% 10% downside breach rate. The plain MACD control had 599 events, +4.570% mean net return, +0.446 percentage points mean excess and 39.40% downside breach rate. These are descriptive comparisons, not randomized trials.

## What the archive does not establish

- No clean holdout, no point-in-time universe, and possible survivorship and selection bias.
- No independent external data audit, confidence intervals, portfolio-level implementation or options analysis.
- Correlated signals and overlapping matched control dates invalidate naive independent-observation inference.
- Incomplete holding windows are excluded according to the frozen legacy rule; results depend on this convention.
- The V12 multi-timeframe Pine indicator was not backtested by this archived study or compiled in this environment.
- The new Python baseline is a separate implementation with different stop rules; its synthetic demo is a code smoke test, not another financial result.

## Reproduce

Obtain authorized access to the original extensionless daily CSV files, including SPY, in a private folder. From repository root:

```sh
python -m pip install -r research/legacy/requirements.txt
python research/verify.py /path/to/private/data
```

The verifier runs the archived checks and replay in a temporary directory and compares both included aggregates. The full four-table comparison was performed at packaging time using the original archive (not bundled here). Alternative data may yield different outputs.
