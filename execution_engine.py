import MetaTrader5 as mt5
import time

class ExecutionEngine:
    def __init__(self):
        # We assume the connection is handled by the Main Bot, 
        # but we check it here just in case.
        pass

    def execute_trade(self, symbol, signal, lot_size, sl_distance, tp_distance):
        """
        Req #5: Places a Market Order (Buy/Sell) with SL and TP.
        
        :param symbol: e.g., "EURUSD"
        :param signal: "BUY" or "SELL"
        :param lot_size: Float (e.g., 0.1)
        :param sl_distance: Distance in PRICE (not pips)
        :param tp_distance: Distance in PRICE (not pips)
        """
        
        # 1. Get current market details
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            print(f"❌ Execution Failed: Symbol {symbol} not found.")
            return False

        # 2. Prepare Order Types
        if signal == "BUY":
            order_type = mt5.ORDER_TYPE_BUY
            price = tick.ask
            # SL is BELOW price for Buy, TP is ABOVE
            sl = price - sl_distance
            tp = price + tp_distance
        
        elif signal == "SELL":
            order_type = mt5.ORDER_TYPE_SELL
            price = tick.bid
            # SL is ABOVE price for Sell, TP is BELOW
            sl = price + sl_distance
            tp = price - tp_distance
        
        else:
            print(f"⚠️ Invalid Signal: {signal}")
            return False

        # 3. Build the Request Dictionary (MT5 Structure)
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(lot_size),
            "type": order_type,
            "price": price,
            "sl": float(sl),
            "tp": float(tp),
            "deviation": 20, # Slippage tolerance in points
            "magic": 123456, # Magic Number to identify bot trades
            "comment": "Python Bot Trade",
            "type_time": mt5.ORDER_TIME_GTC, # Good Till Cancelled
            "type_filling": mt5.ORDER_FILLING_FOK,
        }

        # 4. Send Order
        print(f"📨 Sending {signal} Order: {lot_size} lots of {symbol} @ {price}")
        result = mt5.order_send(request)

        # 5. Verify Result
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"❌ Order Failed: {result.comment}")
            print(f"   Error Code: {result.retcode}")
            return False
        else:
            print(f"✅ Order Executed Successfully!")
            print(f"   Ticket: {result.order}")
            print(f"   Open Price: {result.price}")
            print(f"   SL: {sl:.5f} | TP: {tp:.5f}")
            return True

# ==========================================
# TEST BENCH (Live Demo Trade)
# ==========================================
if __name__ == "__main__":
    # ⚠️ WARNING: THIS WILL PLACE A REAL TRADE ON YOUR DEMO ACCOUNT
    
    # 1. Initialize Connection (Use your specific path if needed!)
    path = r"C:\Program Files\MetaTrader 5\terminal64.exe"
    if not mt5.initialize(path=path):
        print("❌ Failed to connect to MT5")
        quit()

    # 2. Setup Test Trade
    exec_engine = ExecutionEngine()
    
    SYMBOL = "EURUSD"
    TEST_LOT = 0.01      # Smallest size for testing
    SL_DIST = 0.0020     # 20 pips
    TP_DIST = 0.0040     # 40 pips
    
    # 3. Execute a Test BUY
    print("\n--- Testing Live Execution ---")
    exec_engine.execute_trade(SYMBOL, "BUY", TEST_LOT, SL_DIST, TP_DIST)

    # 4. Shutdown
    mt5.shutdown()