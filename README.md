# OpenQuant Research

An early-stage, open research toolkit for evaluating daily market momentum, systematic backtests, and execution assumptions. The goal is reproducible research, not promising returns.

## Research snapshot

The archived V10 experiment was reproduced from cached price histories for 40 equities, with SPY as benchmark. In the 2022–archived cutoff sample, the simpler MACD crossover outperformed V10 under the same legacy 63-session execution assumptions.

| Legacy research (63 sessions) | Mean net trade return | Profit factor |
|---|---:|---:|
| Plain MACD | 1.59% | 1.39 |
| V10 | 0.59% | 1.15 |

These are historical per-trade summaries, not portfolio performance or proof of statistical significance. See [verification and limitations](research/VERIFICATION.md) and [methodology](research/legacy/ORIGINAL_README.md). V12 performance is not established by these results.

## Quick start

Python 3.10+; no dependencies required for the new baseline engine. Download or clone this repository, open a terminal in its root, and run:

```sh
python -m unittest discover -s tests -v
python -m openquant examples/synthetic_daily.csv --hold 15 --out trades_demo.csv
```

Optional editable install: `python -m pip install -e .`. On Windows, use `py` in place of `python` if needed.

To test your own authorized daily price history:

```sh
python -m openquant path/to/your_daily.csv --hold 63 --stop .08 --fee-bps 5
```

Input header: `date,open,high,low,close`. Dates must be ISO YYYY-MM-DD, unique and ascending; OHLC must be positive and internally consistent. Use a coherent split-adjustment convention and daily sessions. This engine does not fetch market data or verify its provenance.

## Components

| Path | Purpose | Origin |
|---|---|---|
| `openquant/` | Daily MACD baseline, gap-aware long-only simulator, CSV CLI | New implementation |
| `tests/` | Deterministic tests for causality, costs, stops, input validation | New |
| `examples/` | Generated synthetic OHLC data, not real stock prices | New |
| `indicators/` | V10 strategy and V12 multi-timeframe indicator | Prior user project |
| `research/legacy/` | Archived V10 methodology, Python replay and checks | Prior user project |
| `research/` | Recomputed aggregate CSVs, reproducibility verifier and limitations | Mixed; see verification |
| `.github/workflows/` | Automated test workflow | New |

The new simulator enters on the next bar open after a close-confirmed signal, applies symmetric transaction fees, models stop gaps, and avoids overlapping trades. Its choice of fixed percentage stop is distinct from the legacy ATR stop. It does not simulate a multi-asset portfolio.

## TradingView

1. Open Pine Editor on a standard candlestick chart.
2. Copy the desired `.pine` file into a new script.
3. Save and add to the chart. Use V10 on daily US equity charts; V12 is a multi-timeframe monitor.
4. Check the chart session, settings, signal timing, and fills independently.

Pine v6 files are preserved from the earlier project. They have not been compiled in this package verification and do not place live orders.

## Roadmap

- [x] Publish-ready baseline engine and local tests.
- [x] Reproduce archived daily research.
- [ ] Validate Pine outputs against independent Python replay.
- [ ] Freeze strategy parameters and collect untouched forward observations.
- [ ] Add point-in-time universe and portfolio-level transaction/position models.
- [ ] Implement walk-forward evaluation and dependence-aware uncertainty estimates.
- [ ] Audit higher-timeframe and intraday signal timing.

## Contributing

Reproducible bug reports, independent validation and tests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Do not submit private API keys, account data or market datasets without permission.

## Licensing and data

The MIT license covers newly created code and documentation where the project owner has rights to license them. The earlier Pine scripts, archived research code and existing research materials are preserved separately; see [NOTICE.md](NOTICE.md). Review ownership, license scope, and market-data terms before public distribution. No raw third-party quote archive is included.

## Disclaimer

Research and educational software only. Not investment advice, not brokerage software, no performance guarantees. Losses are possible.
