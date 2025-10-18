"""
즉시 텔레그램 리포트 전송 테스트 스크립트
"""

import sys
import io
from datetime import datetime

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import config
from src.data_collectors import BinanceCollector
from src.analyzers import OIAnalyzer
from src.bot import TelegramBot


def main():
    print("="*60)
    print("Send Telegram Report NOW - Test Script")
    print("="*60)

    try:
        # 1. 데이터 수집
        print("\n[*] Collecting data from Binance...")
        collector = BinanceCollector()
        data = collector.get_all_data(config.SYMBOLS[0])
        print(f"[+] Data collected for {config.SYMBOLS[0]}")

        # 2. 분석 수행
        print("\n[*] Analyzing data...")
        analyzer = OIAnalyzer()
        report = analyzer.generate_analysis_report(data)

        print(f"\n[*] Analysis Results:")
        print(f"    - Risk Score: {report['risk_score']}/100")
        print(f"    - Risk Level: {report['risk_level']}")
        print(f"    - Current Price: ${report['current_price']:,.2f}")

        # 3. 텔레그램 전송
        print("\n[*] Sending report to Telegram...")
        print(f"    - Bot Token: {config.TELEGRAM_BOT_TOKEN[:20]}...")
        print(f"    - Chat ID: {config.TELEGRAM_CHAT_ID}")

        bot = TelegramBot(
            token=config.TELEGRAM_BOT_TOKEN,
            chat_id=config.TELEGRAM_CHAT_ID
        )

        success = bot.send_report_sync(report)

        if success:
            print("\n" + "="*60)
            print("[+] SUCCESS! Report sent to Telegram!")
            print("    Check your Telegram app for the message.")
            print("="*60 + "\n")
        else:
            print("\n[-] Failed to send report to Telegram.")
            print("    Please check the error messages above.\n")

    except Exception as e:
        print(f"\n[-] Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
