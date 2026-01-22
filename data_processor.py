import pandas as pd
import pandas_ta as ta  # The library we just installed

class DataProcessor:
    def __init__(self, input_file):
        self.input_file = input_file
        self.df = None

    def load_data(self):
        """Loads the raw CSV data."""
        try:
            self.df = pd.read_csv(self.input_file)
            print(f"✅ Loaded {len(self.df)} rows from {self.input_file}")
        except FileNotFoundError:
            print("❌ File not found! Run data_collector.py first.")

    def add_indicators(self):
        """Adds technical indicators (Features) for the ML model."""
        if self.df is None: return

        # 1. Simple Moving Averages (Trend)
        # Helps model see if we are in an uptrend or downtrend
        self.df['SMA_20'] = ta.sma(self.df['close'], length=20)
        self.df['SMA_50'] = ta.sma(self.df['close'], length=50)

        # 2. RSI (Momentum)
        # Helps model see if price is "overbought" or "oversold"
        self.df['RSI'] = ta.rsi(self.df['close'], length=14)

        # 3. ATR (Volatility)
        # Helps model understand how much price is moving
        self.df['ATR'] = ta.atr(self.df['high'], self.df['low'], self.df['close'], length=14)

        print("✅ Added Technical Indicators (SMA, RSI, ATR)")

    def create_target(self):
        """
        Creates the 'Target' column.
        Target = 1 if the NEXT candle's close is higher than CURRENT close.
        Target = 0 if it is lower.
        """
        # We shift 'close' back by 1 to compare current candle vs next candle
        self.df['next_close'] = self.df['close'].shift(-1)
        
        # Define Target: 1 (Buy) if next_close > current_close, else 0 (Sell/Hold)
        self.df['Target'] = (self.df['next_close'] > self.df['close']).astype(int)
        
        # Drop the temporary 'next_close' column
        self.df.drop(columns=['next_close'], inplace=True)
        
        # Check class balance (Are there equal Ups and Downs?)
        counts = self.df['Target'].value_counts()
        print(f"📊 Class Balance:\n{counts}")

    def clean_data(self):
        """Removes NaN values created by indicators."""
        initial_len = len(self.df)
        self.df.dropna(inplace=True)
        print(f"🧹 Cleaned data. Dropped {initial_len - len(self.df)} rows (NaNs).")

    def save_processed(self, output_file):
        self.df.to_csv(output_file, index=False)
        print(f"💾 Processed data saved to {output_file}")

# ==========================================
# MAIN EXECUTION
# ==========================================
if __name__ == "__main__":
    # Settings
    INPUT_FILE = "EURUSD_H1_data.csv"
    OUTPUT_FILE = "EURUSD_H1_processed.csv"

    processor = DataProcessor(INPUT_FILE)
    
    # Run Pipeline
    processor.load_data()
    processor.add_indicators()
    processor.create_target()
    processor.clean_data()
    processor.save_processed(OUTPUT_FILE)
    
    # Show example
    print("\nFirst 5 rows of PROCESSED data:")
    print(processor.df[['time', 'close', 'SMA_20', 'RSI', 'Target']].head())