from structure_vwap import Bar, backtest, summarize


def sample_bar(index: int, high: float, low: float, close: float) -> Bar:
    return Bar(str(index), close, high, low, close, 100)


def main() -> None:
    bars = [sample_bar(i, 10, 9, 9.5) for i in range(8)]
    bars.extend([sample_bar(8, 11.2, 10.0, 11.0), sample_bar(9, 12.2, 10.8, 12.0)])
    trades = backtest(bars)
    for trade in trades:
        print(trade)
    print(summarize(trades))


if __name__ == "__main__":
    main()
