import backtrader as bt
from .supertrend_indicator import SuperTrend

class SuperTrendStrategy(bt.Strategy):
    """
    A positional trading strategy based on the SuperTrend indicator with a multi-stage stop loss.
    - Entry Signal: 1-hour SuperTrend breakout.
    - Initial Stop Loss: Based on 1-hour ATR.
    - Trailing Stop Loss: Activates after a 5R target is hit, based on 15-minute ATR.
    """
    params = (
        ('st_period', 31),
        ('st_multiplier', 4),
        ('initial_sl_atr_period', 14), # ATR period for initial stop loss
        ('tsl_atr_period', 14),         # ATR period for trailing stop loss
        ('tsl_atr_multiplier', 3),      # ATR multiplier for trailing stop
        ('risk_target_multiple', 5.0),  # e.g., 5R
        ('verbose', True),
    )

    def __init__(self):
        # Data feeds: self.datas[0] is 1-hour, self.datas[1] is 15-min
        self.st = SuperTrend(
            self.datas[0],
            period=self.p.st_period,
            multiplier=self.p.st_multiplier
        )
        self.initial_sl_atr = bt.indicators.ATR(self.datas[0], period=self.p.initial_sl_atr_period)
        self.tsl_atr = bt.indicators.ATR(self.datas[1], period=self.p.tsl_atr_period)

        # Crossover signals on 1-hour data
        self.crossover_long = bt.ind.CrossOver(self.datas[0].close, self.st.l.supertrend)
        self.crossover_short = bt.ind.CrossOver(self.st.l.supertrend, self.datas[0].close)

        # Trade state variables
        self.stop_order = None
        self.trailing_stop_active = False
        self.initial_risk = 0
        self.entry_price = 0

    def log(self, txt, dt=None):
        """ Logging function for this strategy"""
        if self.p.verbose:
            dt = dt or self.datas[0].datetime.datetime(0)
            print(f'{dt.isoformat()}, {txt}')

    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f'BUY EXECUTED, Price: {order.executed.price:.2f}, Size: {order.executed.size}')
            elif order.issell():
                self.log(f'SELL EXECUTED, Price: {order.executed.price:.2f}, Size: {order.executed.size}')

            if not self.position: # If the order closed a position
                self.stop_order = None

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log(f'Order Canceled/Margin/Rejected: {order.getstatusname()}')
            if self.stop_order and self.stop_order.ref == order.ref:
                self.stop_order = None

    def notify_trade(self, trade):
        if not trade.isclosed:
            self.entry_price = trade.price
            self.log(f'OPEN TRADE, Size: {trade.size}, Price: {self.entry_price:.2f}')
            return

        self.log(f'CLOSE TRADE, PNL: {trade.pnlcomm:.2f}')
        self.trailing_stop_active = False
        self.initial_risk = 0

    def next(self):
        # Cancel any pending stop order if we are flat
        if not self.position and self.stop_order:
            self.cancel(self.stop_order)
            return

        # Not in the market, check for new entry
        if not self.position:
            # Long entry
            if self.crossover_long[0] > 0:
                sl_price = self.datas[0].close[0] - self.initial_sl_atr[0]
                self.initial_risk = self.datas[0].close[0] - sl_price
                self.buy()
                self.stop_order = self.sell(exectype=bt.Order.Stop, price=sl_price)
                self.log(f'LONG ENTRY @ {self.datas[0].close[0]:.2f}, Initial SL: {sl_price:.2f}')

            # Short entry
            elif self.crossover_short[0] > 0:
                sl_price = self.datas[0].close[0] + self.initial_sl_atr[0]
                self.initial_risk = sl_price - self.datas[0].close[0]
                self.sell()
                self.stop_order = self.buy(exectype=bt.Order.Stop, price=sl_price)
                self.log(f'SHORT ENTRY @ {self.datas[0].close[0]:.2f}, Initial SL: {sl_price:.2f}')

        # In the market, manage the position
        else:
            if not self.trailing_stop_active:
                # Check for 5R target hit
                target_profit = self.initial_risk * self.p.risk_target_multiple
                current_pnl = self.position.size * (self.datas[0].high[0] - self.entry_price) if self.position.size > 0 else self.position.size * (self.datas[0].low[0] - self.entry_price)

                if abs(current_pnl) >= target_profit:
                    self.trailing_stop_active = True
                    self.log(f'TRAIL ACTIVATED. Target profit of {target_profit:.2f} was hit.')
                    if self.stop_order:
                        self.cancel(self.stop_order)

            if self.trailing_stop_active:
                # Use 15-min data for trailing stop calculation
                tsl_atr_val = self.tsl_atr[0] * self.p.tsl_atr_multiplier

                if self.position.size > 0: # Long position
                    new_sl_price = self.datas[1].close[0] - tsl_atr_val
                    if self.stop_order is None or new_sl_price > self.stop_order.created.price:
                        if self.stop_order: self.cancel(self.stop_order)
                        self.stop_order = self.sell(exectype=bt.Order.Stop, price=new_sl_price)
                        self.log(f'Trailing SL for LONG updated to {new_sl_price:.2f}')
                elif self.position.size < 0: # Short position
                    new_sl_price = self.datas[1].close[0] + tsl_atr_val
                    if self.stop_order is None or new_sl_price < self.stop_order.created.price:
                        if self.stop_order: self.cancel(self.stop_order)
                        self.stop_order = self.buy(exectype=bt.Order.Stop, price=new_sl_price)
                        self.log(f'Trailing SL for SHORT updated to {new_sl_price:.2f}')
