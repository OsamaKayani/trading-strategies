from dataclasses import dataclass


@dataclass(frozen=True)
class Bar:
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: float


def rolling_vwap(bars):
    pv = volume = 0.0
    values = []
    for bar in bars:
        typical = (bar.high + bar.low + bar.close) / 3
        pv += typical * bar.volume
        volume += bar.volume
        values.append(pv / volume if volume else typical)
    return values


def breakout_signals(bars, lookback=8):
    bars = list(bars)
    for i in range(lookback, len(bars)):
        window = bars[i-lookback:i]
        if bars[i].close > max(x.high for x in window):
            yield i, "long"
        elif bars[i].close < min(x.low for x in window):
            yield i, "short"

