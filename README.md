# Nifty SuperTrend Positional Strategy Backtester

This project provides a complete backtesting engine for a positional trading strategy on Nifty, using the SuperTrend indicator and a multi-stage ATR-based stop loss. The system is built with Python and the `backtrader` library.

## Strategy Logic

The core strategy is designed for positional trading and is based on the following rules:

- **Asset:** Nifty
- **Primary Timeframe:** 1-hour for entry signals.
- **Secondary Timeframe:** 15-minute for the trailing stop loss.
- **Indicator:** SuperTrend (period 31, multiplier 4).
- **Entry Signal:**
  - **Go Long:** When the 1-hour closing price crosses above the SuperTrend line.
  - **Go Short:** When the 1-hour closing price crosses below the SuperTrend line.
- **Stop Loss Mechanism:**
  1. **Initial Stop Loss:** An initial stop loss is placed based on the 1-hour ATR value at the time of entry.
  2. **Trailing Stop Loss:** If a trade reaches a profit target of 5R (five times the initial risk), a trailing stop loss is activated. This TSL is calculated using the 15-minute ATR value to protect profits more dynamically.

## Project Structure

```
.
├── backtest.py               # The main script to run the backtesting engine.
├── requirements.txt          # All the required Python libraries.
├── create_sample_data.py     # Script to generate sample data for testing.
├── data/
│   └── nifty_1min_data.csv   # Sample 1-minute Nifty data.
├── strategy/
│   ├── supertrend_indicator.py # Custom SuperTrend indicator for backtrader.
│   └── main_strategy.py      # The core trading strategy logic.
└── utils/
    └── zerodha_integration.py  # Module for fetching data from Zerodha's Kite API.
```

## Setup and Installation

1.  **Clone the repository or download the files.**

2.  **Install the required Python libraries:**
    Open your terminal or command prompt and run:
    ```bash
    pip install -r requirements.txt
    ```

## How to Run the Backtest

The backtester runs using a sample 15-day Nifty dataset provided in the `data/` directory.

To run the backtest, execute the `backtest.py` script from your terminal:
```bash
python backtest.py
```

The script will output a summary of the backtest performance, including:
- Final Portfolio Value
- Sharpe Ratio
- Maximum Drawdown
- Total Net Profit/Loss
- Win/Loss statistics

### Note on Plotting
The plotting functionality of `backtrader` is included but has been commented out in `backtest.py` as it can cause errors in certain headless environments (like cloud servers or Docker containers). If you are running this on a local machine with a graphical interface, you can try uncommenting the plotting section at the end of the `backtest.py` file.

## Integrating with Zerodha Kite API

The project includes a module to help you fetch real historical data from Zerodha.

1.  **Get API Credentials:** You need a Zerodha developer account to get an `api_key` and `api_secret`.
2.  **Generate an Access Token:** The `utils/zerodha_integration.py` file contains detailed instructions on how to generate a daily `access_token`. You will need to run a small script manually each day to do this.
3.  **Fetch Data:** Once you have your credentials, you can fill them into the `if __name__ == '__main__':` block of `utils/zerodha_integration.py` and run it to fetch data.
    ```bash
    python utils/zerodha_integration.py
    ```
4.  **Use the Data:** The fetched data can be saved to a CSV file and then loaded into the `backtest.py` script by changing the `data_path` variable.

## Customization

You can easily customize the strategy and backtest settings:

- **Strategy Parameters:** Open `strategy/main_strategy.py` and modify the `params` dictionary to change the SuperTrend period/multiplier, ATR periods, etc.
- **Backtest Settings:** Open `backtest.py` to change the initial `cash`, `commission`, or the `stake` (trade size).
- **Data:** To use a different dataset, simply place your CSV file in the `data/` directory and update the `data_path` in `backtest.py`. Ensure your data has `date`, `open`, `high`, `low`, `close`, and `volume` columns.
