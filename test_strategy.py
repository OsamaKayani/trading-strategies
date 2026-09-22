from structure_vwap import Bar, breakout_signals, rolling_vwap


def bar(i, high, low, close):
    return Bar(str(i), close, high, low, close, 100)


def test_long_breakout():
    rows = [bar(i,10,9,9.5) for i in range(8)] + [bar(8,11.2,10,11)]
    assert list(breakout_signals(rows)) == [(8,"long")]


def test_vwap_length():
    rows = [bar(0,10,9,9.5), bar(1,11,10,10.5)]
    assert len(rolling_vwap(rows)) == 2

