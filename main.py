import time
import json
import pandas as pd
import MetaTrader5 as mt5
from datetime import datetime, timedelta

# Modules
from data_collector import MT5Client
from strategy_manager import StrategyManager
from execution_engine import ExecutionEngine
from notifier import TelegramBot
import pandas_ta as ta

class ForexBot:
    def __init__(self):
        # 1. Load Configuration
        self.load_config()
        
        # 2. Setup Components
        self.client = MT5Client()
        # Override client path with config path
        self.client.path = self.config['path_to_mt5']
        
        self.strategy = StrategyManager()
        # Override strategy settings with config
        self.strategy.risk_per_trade = self.config['trading']['risk_per_trade']
        
        self.executor = ExecutionEngine()
        
        # Setup Telegram
        tg_conf = self.config['telegram']
        self.notifier = TelegramBot(tg_conf['token'], tg_conf['chat_id']) if tg_conf['enabled'] else None

        self.symbol = self.config['trading']['symbol']
        self.running = True

    def load_config(self):
        try:
            with open('config.json', 'r') as f:
                self.config = json.load(f)
            print("✅ Configuration loaded.")
        except Exception as e:
            print(f"❌ Config Error: {e}")
            quit()

    def send_alert(self, msg):
        print(f"🔔 {msg}")
        if self.notifier:
            self.notifier.send_message(msg)

    def run(self):
        self.send_alert(f"🤖 *Bot Started* on {self.symbol} (H1)")
        
        if not self.client.connect():
            self.send_alert("❌ Critical: Failed to connect to MT5")
            return

        while self.running:
            try:
                # Wait for next candle (Revert to 5 sec sleep for testing if needed)
                self.wait_for_next_candle()
                
                print(f"\n⏰ Processing Candle: {datetime.now()}")
                self.process_candle()
                
            except KeyboardInterrupt:
                self.send_alert("🛑 Bot stopped manually.")
                self.running = False
            except Exception as e:
                self.send_alert(f"⚠️ Error: {e}")
                time.sleep(60)

        self.client.shutdown()

    def wait_for_next_candle(self):
        # FOR TESTING ONLY: Sleep 10 seconds
        time.sleep(10) 
        
        # FOR PRODUCTION (Uncomment this later):
        # now = datetime.now()
        # next_hour = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
        # sleep_time = (next_hour - now).total_seconds() + 2
        # time.sleep(sleep_time)

    def process_candle(self):
        # 1. Fetch Data
        df = self.client.get_historical_data(self.symbol, mt5.TIMEFRAME_H1, 100)
        if df is None: return

        # 2. Indicators
        df['SMA_20'] = ta.sma(df['close'], length=20)
        df['SMA_50'] = ta.sma(df['close'], length=50)
        df['RSI'] = ta.rsi(df['close'], length=14)
        df['ATR'] = ta.atr(df['high'], df['low'], df['close'], length=14)

        # 3. Logic
        signal = self.strategy.get_signal(df)
        print(f"🔍 Signal: {signal}")

        # 4. Execute
        if signal != "HOLD":
            balance = mt5.account_info().balance
            price = df['close'].iloc[-1]
            atr = df['ATR'].iloc[-1]
            
            lot, sl, tp = self.strategy.calculate_risk_params(balance, price, atr)
            
            # Execute
            if self.executor.execute_trade(self.symbol, signal, lot, sl, tp):
                self.send_alert(f"✅ *Trade Executed*\nType: {signal}\nSize: {lot}\nPrice: {price}")
            else:
                self.send_alert(f"❌ Order Failed for {signal}")

if __name__ == "__main__":
    bot = ForexBot()
    bot.run()