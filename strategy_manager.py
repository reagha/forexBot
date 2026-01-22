import pandas as pd

class StrategyManager:
    def __init__(self):
        """
        Initializes the Strategy Logic and Risk Management.
        Currently using a Rule-Based approach (Placeholder for AI).
        """
        print("🧠 Loading Strategy Engine (Rule-Based)...")
        
        # --- RISK MANAGEMENT SETTINGS (Requirement #4) ---
        self.risk_per_trade = 0.02   # Risk 2% of account per trade
        self.sl_multiplier = 1.5     # Stop Loss = 1.5x ATR
        self.tp_multiplier = 2.0     # Take Profit = 2.0x ATR

    def get_signal(self, df):
        """
        Requirement #3: Signal Generation
        NEW LOGIC: SMA Crossover (Golden Cross / Death Cross)
        """
        # We need at least 2 rows to detect a 'Cross' (Previous vs Current)
        if len(df) < 2:
            return 'HOLD'
        
        # Get Current and Previous candle data
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        # Check for BUY (Golden Cross)
        # Previous: SMA20 was BELOW SMA50
        # Current: SMA20 is ABOVE SMA50
        if previous['SMA_20'] <= previous['SMA_50'] and current['SMA_20'] > current['SMA_50']:
            return 'BUY'
            
        # Check for SELL (Death Cross)
        # Previous: SMA20 was ABOVE SMA50
        # Current: SMA20 is BELOW SMA50
        elif previous['SMA_20'] >= previous['SMA_50'] and current['SMA_20'] < current['SMA_50']:
            return 'SELL'
            
        return 'HOLD'

    def calculate_risk_params(self, balance, current_price, atr_value):
        """
        Requirement #4 & #6: Risk Management & Trade Management
        Calculates Lot Size, Stop Loss, and Take Profit.
        """
        # 1. Calculate Risk Amount ($)
        risk_amount = balance * self.risk_per_trade
        
        # 2. Calculate Stop Loss Distance (based on Volatility/ATR)
        sl_distance = atr_value * self.sl_multiplier
        tp_distance = atr_value * self.tp_multiplier
        
        # 3. Calculate Lot Size
        # Formula: Lot = Risk Amount / (SL Distance * Contract Size)
        # Standard Lot Contract Size = 100,000 units
        # Simplified approximation for EURUSD ($10 per pip per lot)
        pip_value_per_lot = 10 
        
        # Convert SL distance to pips (Approximate for 5-digit broker)
        sl_pips = sl_distance * 10000
        
        if sl_pips == 0: return 0.01, 0, 0 # Safety check

        lot_size = risk_amount / (sl_pips * pip_value_per_lot)
        lot_size = round(lot_size, 2) # Round to 2 decimal places

        # Hard Limits (Requirement #4 - Trade Caps)
        if lot_size < 0.01: lot_size = 0.01
        if lot_size > 5.0: lot_size = 5.0  # Max lot cap

        return lot_size, sl_distance, tp_distance

# ==========================================
# TEST BENCH
# ==========================================
if __name__ == "__main__":
    # Load data from Iteration 2
    try:
        df = pd.read_csv("EURUSD_H1_processed.csv")
        
        # Initialize
        strategy = StrategyManager()
        
        # 1. Test Signal
        print("\n--- Testing Signal Logic ---")
        # Let's pretend the last row has RSI 25 and Close > SMA (Force a buy scenario for testing)
        # We modify the last row in memory just to test the logic
        df.loc[df.index[-1], 'RSI'] = 25
        df.loc[df.index[-1], 'SMA_50'] = df.iloc[-1]['close'] - 0.0010 # Ensure Close > SMA
        
        signal = strategy.get_signal(df)
        print(f"Latest Candle Stats: RSI={df.iloc[-1]['RSI']}, Close={df.iloc[-1]['close']}")
        print(f"🚦 Final Signal: {signal}")
        
        # 2. Test Risk Management
        print("\n--- Testing Risk Management ---")
        balance = 10000
        price = 1.1000
        atr = 0.0020 # 20 pips volatility
        
        lot, sl, tp = strategy.calculate_risk_params(balance, price, atr)
        
        print(f"💰 Balance: ${balance}")
        print(f"✅ Lot Size: {lot}")
        print(f"🛑 Stop Loss: {price - sl:.5f} (Dist: {sl:.5f})")
        print(f"🎯 Take Profit: {price + tp:.5f} (Dist: {tp:.5f})")
        
    except FileNotFoundError:
        print("❌ Data file not found. Run Iteration 1 & 2 first.")