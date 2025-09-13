import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def download_data(ticker, start_date, end_date):
    """Downloads historical stock data."""
    data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=True)
    return data

def moving_average_crossover_strategy(data, short_window=50, long_window=200):
    """Implements the moving average crossover strategy."""
    signals = pd.DataFrame(index=data.index)
    signals['price'] = data['Close']
    signals['short_mavg'] = data['Close'].rolling(window=short_window, min_periods=1, center=False).mean()
    signals['long_mavg'] = data['Close'].rolling(window=long_window, min_periods=1, center=False).mean()

    signals['signal'] = 0.0
    start_index = signals.index[short_window]
    signals.loc[start_index:, 'signal'] = np.where(
        signals['short_mavg'][start_index:] > signals['long_mavg'][start_index:], 1.0, 0.0
    )
    signals['positions'] = signals['signal'].diff()

    return signals

def backtest_strategy(signals, initial_capital=1000000.0):
    """Backtests the trading strategy using a vectorized approach."""
    shares_to_trade = 100

    positions = pd.DataFrame(index=signals.index).fillna(0.0)
    positions['NIFTY_shares'] = shares_to_trade * signals['signal']

    portfolio = pd.DataFrame(index=signals.index)
    portfolio['holdings'] = positions['NIFTY_shares'] * signals['price']

    pos_diff = positions['NIFTY_shares'].diff().fillna(0)

    trade_cost = pos_diff * signals['price']

    portfolio['cash'] = initial_capital - trade_cost.cumsum()

    portfolio['total'] = portfolio['cash'] + portfolio['holdings']
    portfolio['returns'] = portfolio['total'].pct_change()

    return portfolio

def calculate_performance_metrics(portfolio, risk_free_rate=0.0):
    """Calculates performance metrics."""
    if portfolio['total'].isnull().all() or (portfolio['total'] == portfolio['total'].iloc[0]).all():
        return 0.0, 0.0, 0.0, 0.0

    total_return = (portfolio['total'].iloc[-1] - portfolio['total'].iloc[0]) / portfolio['total'].iloc[0]

    returns = portfolio['returns'].fillna(0)
    days = (portfolio.index[-1] - portfolio.index[0]).days

    if days == 0:
        annualized_return = 0.0
    else:
        annualized_return = (1 + total_return) ** (365.0 / days) - 1

    annualized_volatility = returns.std() * np.sqrt(252)
    if annualized_volatility == 0:
        sharpe_ratio = 0.0
    else:
        sharpe_ratio = (annualized_return - risk_free_rate) / annualized_volatility

    rolling_max = portfolio['total'].cummax()
    daily_drawdown = portfolio['total'] / rolling_max - 1.0
    max_drawdown = daily_drawdown.min()

    return total_return, annualized_return, sharpe_ratio, max_drawdown

def plot_results(signals, portfolio):
    """Plots the trading signals and equity curve."""
    fig = plt.figure(figsize=(12, 12))
    ax1 = fig.add_subplot(211, ylabel='Price in INR')
    signals['price'].plot(ax=ax1, color='r', lw=2.)
    signals[['short_mavg', 'long_mavg']].plot(ax=ax1, lw=2.)

    ax1.plot(signals.loc[signals.positions == 1.0].index,
             signals.short_mavg[signals.positions == 1.0],
             '^', markersize=10, color='m', label='Buy Signal')

    ax1.plot(signals.loc[signals.positions == -1.0].index,
             signals.short_mavg[signals.positions == -1.0],
             'v', markersize=10, color='k', label='Sell Signal')
    plt.legend()
    plt.title('NIFTY 50 Moving Average Crossover Strategy')

    ax2 = fig.add_subplot(212, ylabel='Portfolio value in INR')
    portfolio['total'].plot(ax=ax2, lw=2.)

    ax2.plot(portfolio.loc[signals.positions == 1.0].index,
             portfolio.total[signals.positions == 1.0],
             '^', markersize=10, color='m')

    ax2.plot(portfolio.loc[signals.positions == -1.0].index,
             portfolio.total[signals.positions == -1.0],
             'v', markersize=10, color='k')

    plt.legend(['Portfolio Value', 'Buy Signal', 'Sell Signal'])
    plt.title('Equity Curve')

    plt.tight_layout()
    plt.savefig('trading_results.png')

if __name__ == "__main__":
    ticker = '^NSEI'
    start_date = '2010-01-01'
    end_date = '2024-01-01'
    initial_capital = 1000000.0
    short_window = 50
    long_window = 200

    data = download_data(ticker, start_date, end_date)

    if data.empty:
        print(f"No data found for ticker {ticker} from {start_date} to {end_date}.")
    else:
        signals = moving_average_crossover_strategy(data, short_window, long_window)
        portfolio = backtest_strategy(signals, initial_capital)
        total_return, annualized_return, sharpe_ratio, max_drawdown = calculate_performance_metrics(portfolio)

        print(f"Backtest Results for {ticker}")
        print(f"Period: {start_date} - {end_date}")
        print(f"Initial Capital: {initial_capital:,.2f} INR")
        print(f"Final Capital: {portfolio['total'].iloc[-1]:,.2f} INR")
        print("-" * 30)
        print(f"Total Return: {total_return:.2%}")
        print(f"Annualized Return: {annualized_return:.2%}")
        print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
        print(f"Maximum Drawdown: {max_drawdown:.2%}")
        print("-" * 30)

        plot_results(signals, portfolio)
        print("Plots saved to trading_results.png")
