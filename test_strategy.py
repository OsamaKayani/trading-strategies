import pytest

from structure_vwap import Bar, backtest, breakout_signals, rolling_vwap, summarize


def bar(index: int, high: float, low: float, close: float) -> Bar:
    return Bar(str(index), close, high, low, close, 100)


def test_long_breakout_signal():
    rows = [bar(i, 10, 9, 9.5) for i in range(8)] + [bar(8, 11.2, 10, 11)]
    assert list(breakout_signals(rows)) == [(8, "long")]


def test_breakout_reaches_one_r_target():
    rows = [bar(i, 10, 9, 9.5) for i in range(8)]
    rows += [bar(8, 11.2, 10.0, 11.0), bar(9, 12.2, 10.8, 12.0)]
    assert backtest(rows)[0].pnl_r == 1.0


def test_ambiguous_bar_uses_conservative_fill():
    rows = [bar(i, 10, 9, 9.5) for i in range(8)]
    rows += [bar(8, 11.2, 10.0, 11.0), bar(9, 12.2, 9.8, 11.0)]
    assert backtest(rows)[0].pnl_r == -1.0


def test_vwap_handles_zero_volume():
    row = Bar("0", 9.5, 10, 9, 9.5, 0)
    assert rolling_vwap([row]) == pytest.approx([(10 + 9 + 9.5) / 3])


def test_summary_tracks_drawdown():
    rows = [bar(i, 10, 9, 9.5) for i in range(8)]
    rows += [bar(8, 11.2, 10.0, 11.0), bar(9, 12.2, 9.8, 11.0)]
    summary = summarize(backtest(rows))
    assert summary.trades == 1
    assert summary.max_drawdown_r == 1.0


def test_invalid_ohlc_is_rejected():
    with pytest.raises(ValueError, match="high"):
        Bar("bad", 10, 9, 8, 11, 100)
