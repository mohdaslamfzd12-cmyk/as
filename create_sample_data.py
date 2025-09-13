import pandas as pd
import numpy as np
import datetime

def generate_nifty_data(days=10):
    """
    Generates a sample Nifty 1-minute OHLCV dataset for a specified number of days.
    """
    print(f"Generating sample Nifty 1-minute data for {days} days...")

    # Define trading hours (9:15 AM to 3:30 PM)
    market_open_time = datetime.time(9, 15)
    market_close_time = datetime.time(15, 30)

    # Create a date range for trading days
    start_date = pd.to_datetime('2023-01-01')
    business_days = pd.bdate_range(start=start_date, periods=days)

    all_minutes_data = []

    for day in business_days:
        # Create a timestamp range for each trading day
        day_start = day.replace(hour=market_open_time.hour, minute=market_open_time.minute)
        day_end = day.replace(hour=market_close_time.hour, minute=market_close_time.minute)
        timestamps = pd.date_range(start=day_start, end=day_end, freq='1min')

        # Initial values for the day
        start_price = 18000 + np.random.uniform(-100, 100)
        last_close = start_price

        for ts in timestamps:
            # Generate realistic price movements
            open_price = last_close + np.random.uniform(-2, 2)
            high_price = open_price + np.random.uniform(0, 5)
            low_price = open_price - np.random.uniform(0, 5)
            close_price = np.random.uniform(low_price, high_price)
            volume = np.random.randint(10000, 100000)

            all_minutes_data.append({
                'date': ts,
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume
            })

            last_close = close_price

    df = pd.DataFrame(all_minutes_data)
    df['date'] = pd.to_datetime(df['date'])

    # Save to CSV
    output_path = 'data/nifty_1min_data.csv'
    df.to_csv(output_path, index=False)
    print(f"Sample data successfully generated and saved to '{output_path}'")

if __name__ == '__main__':
    generate_nifty_data(days=15) # Generate 15 days of data for a reasonable backtest
