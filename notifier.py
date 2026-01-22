import requests

class TelegramBot:
    def __init__(self, token, chat_id):
        self.token = token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{self.token}/sendMessage"

    def send_message(self, message):
        """Sends a message to your Telegram."""
        if "YOUR_TOKEN" in self.token:
            print("⚠️ Telegram token not set. Skipping alert.")
            return

        payload = {
            "chat_id": self.chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }
        
        try:
            print(f"📨 Sending message to {self.chat_id}...")
            response = requests.post(self.base_url, data=payload)
            
            # Check if Telegram accepted it
            if response.status_code == 200:
                print("✅ Telegram Message Sent Successfully!")
            else:
                print(f"❌ Telegram Error {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"❌ Connection Failed: {e}")

if __name__ == "__main__":
    # --------------------------------------------------------
    # USE YOUR NEW TOKEN HERE (After revoking the old one)
    # --------------------------------------------------------
    TOKEN = "7982198664:AAEgrJLiLvTg2h07JYA9Q9uok3edUO-lZ7A" 
    CHAT_ID = "5342273235"
    
    bot = TelegramBot(TOKEN, CHAT_ID)
    bot.send_message("🚀 *Forex Bot* is online and ready to trade!")