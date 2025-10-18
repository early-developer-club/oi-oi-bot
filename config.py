import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# Exchange API Configuration
BINANCE_API_KEY = os.getenv('BINANCE_API_KEY', '')
BINANCE_API_SECRET = os.getenv('BINANCE_API_SECRET', '')

# Monitoring Settings
CHECK_INTERVAL_HOURS = int(os.getenv('CHECK_INTERVAL_HOURS', 4))
ALERT_THRESHOLD_SCORE = int(os.getenv('ALERT_THRESHOLD_SCORE', 70))

# Symbols to monitor
SYMBOLS = ['BTC/USDT']

# OI Analysis Thresholds
OI_SURGE_THRESHOLD_24H = 15  # 24시간 OI 증가율 임계값 (%)
OI_TO_MARKETCAP_HIGH = 0.15  # OI/시가총액 비율 위험 임계값
OI_TO_MARKETCAP_CRITICAL = 0.25  # OI/시가총액 비율 치명적 임계값
