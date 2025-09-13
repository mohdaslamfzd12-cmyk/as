import backtrader as bt

class SuperTrend(bt.Indicator):
    """
    SuperTrend Indicator
    """
    params = (
        ('period', 7),
        ('multiplier', 3),
    )
    lines = ('supertrend',)
    plotinfo = dict(subplot=False)

    def __init__(self):
        self.atr = bt.indicators.ATR(self.data, period=self.p.period)
        # HL2 is a typical choice for the median price
        self.hl2 = (self.data.high + self.data.low) / 2
        self.upper_band = self.hl2 + self.p.multiplier * self.atr
        self.lower_band = self.hl2 - self.p.multiplier * self.atr

        # Initial trend direction (1 for uptrend, -1 for downtrend)
        self.trend = 1

    def next(self):
        # On the first bar, initialize supertrend to the lower band
        if len(self) == 1:
            self.l.supertrend[0] = self.lower_band[0]
            return

        # Previous supertrend value
        prev_st = self.l.supertrend[-1]

        # Trend direction check and update
        if self.trend == 1: # Uptrend
            if self.data.close[0] < prev_st:
                self.trend = -1
                self.l.supertrend[0] = self.upper_band[0]
            else:
                self.l.supertrend[0] = max(self.lower_band[0], prev_st)
        else: # Downtrend
            if self.data.close[0] > prev_st:
                self.trend = 1
                self.l.supertrend[0] = self.lower_band[0]
            else:
                self.l.supertrend[0] = min(self.upper_band[0], prev_st)
