import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime
import pytz

class MT5Client:
    def __init__(self):
        self.connected = False
        # ---------------------------------------------------------
        # YOUR WORKING PATH
        # ---------------------------------------------------------
        self.path = r"C:\Program Files\MetaTrader 5\terminal64.exe"

    def connect(self):
        """Attempts to initialize the MT5 connection."""
        # We use the path that worked in your test
        if not mt5.initialize(path=self.path):
            print("❌ Start-up failed. Error code =", mt5.last_error())
            return False
        
        print("✅ Connected to MetaTrader 5")
        self.connected = True
        return True

    def get_historical_data(self, symbol, timeframe, num_candles):
        """
        Downloads historical data.
        """
        if not self.connected:
            if not self.connect():
                return None

        # Set timezone to UTC
        timezone = pytz.timezone("Etc/UTC")
        now = datetime.now(timezone)

        # Fetch data
        print(f"⏳ Fetching {num_candles} candles for {symbol}...")
        rates = mt5.copy_rates_from(symbol, timeframe, now, num_candles)

        if rates is None or len(rates) == 0:
            print(f"❌ Failed to get data for {symbol}. Check if symbol name matches exactly.")
            print("Error code:", mt5.last_error())
            return None

        # Convert to DataFrame
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        
        # Select columns
        df = df[['time', 'open', 'high', 'low', 'close', 'tick_volume']]
        
        print(f"✅ Success! Retrieved {len(df)} candles.")
        return df

    def shutdown(self):
        mt5.shutdown()
        print("📴 Connection closed")

# ==========================================
# MAIN EXECUTION
# ==========================================
if __name__ == "__main__":
    client = MT5Client()
    
    if client.connect():
        # Settings
        SYMBOL = "EURUSD"          # Make sure this matches your Market Watch
        TIMEFRAME = mt5.TIMEFRAME_H1
        CANDLES = 50000              # Let's get 2000 hours of data
        
        data = client.get_historical_data(SYMBOL, TIMEFRAME, CANDLES)
        
        if data is not None:
            filename = f"{SYMBOL}_H1_data.csv"
            data.to_csv(filename, index=False)
            print(f"💾 Data saved to {filename}")
            print(data.head())
        
    client.shutdown()