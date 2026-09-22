# Structure Break + VWAP Backtest

A dependency-free event-driven backtest for one deliberately narrow hypothesis: break of recent structure, signal-bar stop, and a minimum 1R target aligned toward session VWAP. It produces explicit trades plus win rate, total R, and maximum drawdown in R.

```bash
python -m pip install -e ".[dev]"
python example_backtest.py
pytest -q
```

## Assumptions that matter

- Entries occur at the signal bar close; fees, spread and slippage are not modeled.
- A bar that touches stop and target is counted as a stop because OHLC data cannot reveal intrabar order.
- Only one position is open at a time.
- VWAP is cumulative across the supplied session; callers must split multi-session data first.

This is research software, not financial advice. It makes no profitability claim without a named dataset, costs, and out-of-sample evaluation.
