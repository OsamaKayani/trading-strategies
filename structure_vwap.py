from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Bar:
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: float

    def __post_init__(self) -> None:
        values = (self.open, self.high, self.low, self.close, self.volume)
        if not all(isfinite(value) for value in values):
            raise ValueError("bar values must be finite")
        if self.high < max(self.open, self.close, self.low):
            raise ValueError("high is inconsistent with OHLC values")
        if self.low > min(self.open, self.close, self.high):
            raise ValueError("low is inconsistent with OHLC values")
        if self.volume < 0:
            raise ValueError("volume cannot be negative")


@dataclass(frozen=True)
class Trade:
    direction: str
    entry_time: str
    entry: float
    exit_time: str
    exit: float
    pnl_r: float
    reason: str


@dataclass(frozen=True)
class BacktestSummary:
    trades: int
    wins: int
    losses: int
    win_rate: float
    total_r: float
    max_drawdown_r: float


def rolling_vwap(bars: Iterable[Bar]) -> list[float]:
    price_volume = 0.0
    volume = 0.0
    values: list[float] = []
    for bar in bars:
        typical_price = (bar.high + bar.low + bar.close) / 3
        price_volume += typical_price * bar.volume
        volume += bar.volume
        values.append(price_volume / volume if volume else typical_price)
    return values


def breakout_signals(bars: Iterable[Bar], lookback: int = 8):
    if lookback < 2:
        raise ValueError("lookback must be at least 2")
    rows = list(bars)
    for index in range(lookback, len(rows)):
        window = rows[index - lookback : index]
        if rows[index].close > max(item.high for item in window):
            yield index, "long"
        elif rows[index].close < min(item.low for item in window):
            yield index, "short"


def backtest(rows: Iterable[Bar], lookback: int = 8) -> list[Trade]:
    """Test structure breaks with a signal-bar stop and a minimum 1R target.

    A bar touching stop and target is counted as a stop. This conservative rule
    avoids inventing an intrabar sequence from OHLC data.
    """
    bars = list(rows)
    vwap = rolling_vwap(bars)
    trades: list[Trade] = []
    index = lookback

    while index < len(bars) - 1:
        window = bars[index - lookback : index]
        signal = bars[index]
        if signal.close > max(item.high for item in window):
            direction = "long"
        elif signal.close < min(item.low for item in window):
            direction = "short"
        else:
            index += 1
            continue

        entry = signal.close
        stop = signal.low if direction == "long" else signal.high
        risk = abs(entry - stop)
        if risk == 0:
            index += 1
            continue

        one_r = entry + risk if direction == "long" else entry - risk
        target = max(one_r, vwap[index]) if direction == "long" else min(one_r, vwap[index])

        for exit_index in range(index + 1, len(bars)):
            future = bars[exit_index]
            stop_hit = future.low <= stop if direction == "long" else future.high >= stop
            target_hit = future.high >= target if direction == "long" else future.low <= target
            if stop_hit or target_hit:
                won = target_hit and not stop_hit
                trades.append(
                    Trade(
                        direction=direction,
                        entry_time=signal.timestamp,
                        entry=entry,
                        exit_time=future.timestamp,
                        exit=target if won else stop,
                        pnl_r=1.0 if won else -1.0,
                        reason="target" if won else "stop",
                    )
                )
                index = exit_index
                break
        else:
            break
        index += 1
    return trades


def summarize(trades: Iterable[Trade]) -> BacktestSummary:
    rows = list(trades)
    wins = sum(item.pnl_r > 0 for item in rows)
    equity = peak = max_drawdown = 0.0
    for trade in rows:
        equity += trade.pnl_r
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, peak - equity)
    return BacktestSummary(
        trades=len(rows),
        wins=wins,
        losses=len(rows) - wins,
        win_rate=wins / len(rows) if rows else 0.0,
        total_r=sum(item.pnl_r for item in rows),
        max_drawdown_r=max_drawdown,
    )
