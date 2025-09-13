import logging
from kiteconnect import KiteConnect
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)

class ZerodhaDataFetcher:
    """
    A class to fetch historical market data using the Zerodha Kite Connect API.

    **IMPORTANT:**
    To use this, you need to have a Zerodha Kite developer account and have your
    API key and secret. You will also need to generate an access token.

    Steps:
    1.  Go to https://developers.kite.trade/ to create an app and get your `api_key` and `api_secret`.
    2.  Use the Kite Connect Python library to generate an `access_token`. This is typically a one-time
        manual process that you can do via a separate script. The access token is valid for 24 hours.
        For automated daily generation, you would need to use something like Selenium to automate
        the login process, which is beyond the scope of this example.

    A simple script to generate an access token might look like this:
    --------------------------------------------------------------------
    from kiteconnect import KiteConnect

    api_key = "YOUR_API_KEY"
    api_secret = "YOUR_API_SECRET"

    kite = KiteConnect(api_key=api_key)

    # Print the login URL and manually log in to get the request_token
    print(kite.login_url())

    # After logging in, the redirect URL will have a `request_token` parameter.
    # Paste it here.
    request_token = "PASTE_YOUR_REQUEST_TOKEN_HERE"

    try:
        data = kite.generate_session(request_token, api_secret=api_secret)
        access_token = data["access_token"]
        print(f"Your access token is: {access_token}")
    except Exception as e:
        print(f"Error generating session: {e}")
    --------------------------------------------------------------------
    """
    def __init__(self, api_key, api_secret, access_token):
        if not all([api_key, api_secret, access_token]):
            raise ValueError("API key, secret, and access token must be provided.")

        self.kite = KiteConnect(api_key=api_key)
        self.kite.set_access_token(access_token)
        logging.info("Kite Connect session initialized successfully.")

    def get_instrument_token(self, symbol, exchange='NFO'):
        """
        Gets the instrument token for a given symbol.
        Note: Nifty 50 index is 'NIFTY 50' on 'NSE', Nifty futures are different.
        Example: For Nifty 50 index, use symbol='NIFTY 50', exchange='NSE'
        """
        try:
            instruments = self.kite.instruments(exchange)
            for instrument in instruments:
                if instrument['tradingsymbol'] == symbol:
                    return instrument['instrument_token']
            raise ValueError(f"Symbol '{symbol}' not found in exchange '{exchange}'.")
        except Exception as e:
            logging.error(f"Error fetching instrument token for {symbol}: {e}")
            return None

    def fetch_historical_data(self, instrument_token, from_date, to_date, interval):
        """
        Fetches historical data for a given instrument.

        :param instrument_token: The instrument token for the asset.
        :param from_date: The start date in 'YYYY-MM-DD' format.
        :param to_date: The end date in 'YYYY-MM-DD' format.
        :param interval: The data interval (e.g., 'minute', 'hour', 'day', '15minute').
        :return: A pandas DataFrame with the historical data, or None if an error occurs.
        """
        try:
            logging.info(f"Fetching data for token {instrument_token} from {from_date} to {to_date} at {interval} interval.")
            records = self.kite.historical_data(instrument_token, from_date, to_date, interval)
            df = pd.DataFrame(records)
            df['date'] = pd.to_datetime(df['date'])
            logging.info(f"Successfully fetched {len(df)} records.")
            return df
        except Exception as e:
            logging.error(f"Error fetching historical data: {e}")
            return None

if __name__ == '__main__':
    print("--- Zerodha Data Fetcher Example ---")
    print("This is a demonstration module. To use it, you must:")
    print("1. Fill in your actual API credentials below.")
    print("2. Run this script to see how it fetches data.")

    # --- IMPORTANT: REPLACE WITH YOUR ACTUAL CREDENTIALS ---
    API_KEY = "YOUR_API_KEY"
    API_SECRET = "YOUR_API_SECRET"
    ACCESS_TOKEN = "YOUR_ACCESS_TOKEN" # Must be generated daily

    # Example usage:
    if API_KEY != "YOUR_API_KEY":
        # Initialize the fetcher
        fetcher = ZerodhaDataFetcher(api_key=API_KEY, api_secret=API_SECRET, access_token=ACCESS_TOKEN)

        # Get instrument token for Nifty 50 Index
        # For Nifty futures, the symbol will be different (e.g., 'NIFTY23SEPFUT')
        nifty_token = fetcher.get_instrument_token(symbol='NIFTY 50', exchange='NSE')

        if nifty_token:
            # Fetch 15 days of 1-minute data
            from_date = "2023-01-01"
            to_date = "2023-01-15"
            interval = "minute"

            nifty_data = fetcher.fetch_historical_data(nifty_token, from_date, to_date, interval)

            if nifty_data is not None and not nifty_data.empty:
                print("\nSuccessfully fetched data. Here's a sample:")
                print(nifty_data.head())

                # You could save this data to a CSV to be used by the backtester:
                # nifty_data.to_csv('data/nifty_data_from_kite.csv', index=False)
                # print("\nData saved to 'data/nifty_data_from_kite.csv'")
    else:
        print("\nPlease update the placeholder API credentials in the script to run the example.")
