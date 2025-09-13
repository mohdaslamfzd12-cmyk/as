import backtrader as bt
import pandas as pd
from strategy.main_strategy import SuperTrendStrategy
# import matplotlib
# matplotlib.use('Agg') # Use a non-interactive backend

def run_backtest():
    """
    Main function to run the backtest.
    """
    cerebro = bt.Cerebro()

    # 1. Load Data
    data_path = 'data/nifty_1min_data.csv'
    df = pd.read_csv(data_path, parse_dates=['date'])
    df.set_index('date', inplace=True)

    # Create a 1-minute data feed and resample
    data_1min = bt.feeds.PandasData(dataname=df)
    cerebro.resampledata(data_1min, timeframe=bt.TimeFrame.Minutes, compression=60, name='1hour_data')
    cerebro.resampledata(data_1min, timeframe=bt.TimeFrame.Minutes, compression=15, name='15min_data')

    # 2. Add Strategy
    cerebro.addstrategy(SuperTrendStrategy, verbose=False)

    # 3. Configure Backtest
    cerebro.broker.set_cash(100000.0)
    cerebro.broker.setcommission(commission=0.0002)
    cerebro.addsizer(bt.sizers.FixedSize, stake=1)

    # 4. Add Analyzers
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe_ratio', timeframe=bt.TimeFrame.Days)
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trade_analyzer')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')

    # 5. Run Backtest
    print("Starting Portfolio Value: %.2f" % cerebro.broker.getvalue())
    results = cerebro.run()
    print("Final Portfolio Value: %.2f" % cerebro.broker.getvalue())

    # 6. Print Analysis Results
    strat = results[0]
    sharpe = strat.analyzers.sharpe_ratio.get_analysis()
    drawdown = strat.analyzers.drawdown.get_analysis()
    trade_analysis = strat.analyzers.trade_analyzer.get_analysis()
    returns = strat.analyzers.returns.get_analysis()

    print("\n--- Backtest Results ---")
    print(f"Sharpe Ratio: {sharpe.get('sharperatio', 'N/A')}")
    print(f"Max Drawdown: {drawdown.max.drawdown:.2f}%")

    if trade_analysis.total.total > 0:
        print(f"Total Net PnL: {trade_analysis.pnl.net.total:.2f}")
        print(f"Total Trades: {trade_analysis.total.total}")
        print(f"Winning Trades: {trade_analysis.won.total}")
        print(f"Losing Trades: {trade_analysis.lost.total}")
        print(f"Win Rate: {(trade_analysis.won.total / trade_analysis.total.total) * 100:.2f}%")
    else:
        print("No trades were executed.")

    # 7. Plot Results (Commented out due to environment issues)
    # print("\nGenerating plot... (disabled in this environment)")
    # try:
    #     fig = cerebro.plot(style='candlestick', barup='green', bardown='red', iplot=False)
    #     if fig:
    #         fig[0][0].savefig('backtest_plot.png', dpi=300)
    #         print("Plot saved to 'backtest_plot.png'")
    # except Exception as e:
    #     print(f"Could not generate plot due to: {e}")


if __name__ == '__main__':
    run_backtest()
