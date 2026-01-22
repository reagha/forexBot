import pandas as pd
import matplotlib.pyplot as plt
from strategy_manager import StrategyManager

class Backtester:
    def __init__(self, data_file, initial_balance=10000):
        self.data_file = data_file
        self.balance = initial_balance
        self.initial_balance = initial_balance
        self.trades = []
        self.equity_curve = [initial_balance]
        
        # Initialize the strategy module
        self.strategy = StrategyManager()

    def run_backtest(self):
        """Simulates trading over historical data."""
        print("⏳ Loading data for backtest...")
        df = pd.read_csv(self.data_file)
        
        # We need a loop to simulate time moving forward
        # We start at index 50 to have enough data for indicators
        print(f"🚀 Starting simulation on {len(df)} candles...")
        
        in_position = False
        position_type = None # 'BUY' or 'SELL'
        entry_price = 0
        sl_price = 0
        tp_price = 0
        lot_size = 0

        for i in range(50, len(df)):
            # Create a "window" of data up to current time 'i'
            # We wrap it in a DataFrame because StrategyManager expects a DataFrame
            current_slice = df.iloc[:i+1]
            current_candle = df.iloc[i]
            
            curr_price = current_candle['close']
            curr_high = current_candle['high']
            curr_low = current_candle['low']
            curr_atr = current_candle['ATR']
            timestamp = current_candle['time']

            # --- 1. Check if we need to CLOSE a position ---
            if in_position:
                result = 0
                closed = False
                
                # Check BUY Exit
                if position_type == "BUY":
                    if curr_low <= sl_price: # SL Hit
                        result = (sl_price - entry_price) * lot_size * 100000 # Standard lot
                        closed = True
                        reason = "SL"
                    elif curr_high >= tp_price: # TP Hit
                        result = (tp_price - entry_price) * lot_size * 100000
                        closed = True
                        reason = "TP"

                # Check SELL Exit
                elif position_type == "SELL":
                    if curr_high >= sl_price: # SL Hit
                        result = (entry_price - sl_price) * lot_size * 100000
                        closed = True
                        reason = "SL"
                    elif curr_low <= tp_price: # TP Hit
                        result = (entry_price - tp_price) * lot_size * 100000
                        closed = True
                        reason = "TP"

                if closed:
                    self.balance += result
                    self.trades.append({
                        'time': timestamp,
                        'type': position_type,
                        'profit': result,
                        'balance': self.balance,
                        'reason': reason
                    })
                    in_position = False
                    position_type = None

            # --- 2. Check if we need to OPEN a position ---
            if not in_position:
                # Ask Strategy Manager for a signal
                signal = self.strategy.get_signal(current_slice)
                
                if signal != "HOLD":
                    # Calculate Risk
                    lot, sl_dist, tp_dist = self.strategy.calculate_risk_params(self.balance, curr_price, curr_atr)
                    
                    # Execute (Simulated)
                    in_position = True
                    position_type = signal
                    entry_price = curr_price
                    lot_size = lot
                    
                    if signal == "BUY":
                        sl_price = curr_price - sl_dist
                        tp_price = curr_price + tp_dist
                    elif signal == "SELL":
                        sl_price = curr_price + sl_dist
                        tp_price = curr_price - tp_dist

            # Track equity curve
            self.equity_curve.append(self.balance)

        print("✅ Backtest Complete.")

    def show_performance(self):
        """Generates the Report Card (Req #9)."""
        if len(self.trades) == 0:
            print("⚠️ No trades were made.")
            return

        df_trades = pd.DataFrame(self.trades)
        
        wins = df_trades[df_trades['profit'] > 0]
        losses = df_trades[df_trades['profit'] <= 0]
        
        win_rate = len(wins) / len(df_trades) * 100
        total_profit = self.balance - self.initial_balance
        
        print("\n📊 === PERFORMANCE REPORT ===")
        print(f"Total Trades: {len(df_trades)}")
        print(f"Win Rate:     {win_rate:.2f}%")
        print(f"Net Profit:   ${total_profit:.2f}")
        print(f"Final Balance: ${self.balance:.2f}")
        
        # Plotting
        plt.figure(figsize=(10, 5))
        plt.plot(self.equity_curve)
        plt.title(f"Equity Curve (Final: ${self.balance:.2f})")
        plt.xlabel("Hours")
        plt.ylabel("Balance ($)")
        plt.show()

# ==========================================
# MAIN EXECUTION
# ==========================================
if __name__ == "__main__":
    # Settings
    DATA_FILE = "EURUSD_H1_processed.csv"
    
    # Run
    tester = Backtester(DATA_FILE)
    tester.run_backtest()
    tester.show_performance()