"""
OI-OI Bot - Open Interest Monitoring Bot
메인 실행 스크립트
"""

import sys
import io
import schedule
import time
from datetime import datetime

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import config
from src.data_collectors import BinanceCollector
from src.analyzers import OIAnalyzer
from src.bot import TelegramBot


def run_analysis():
    """분석을 실행하고 리포트를 전송하는 함수"""
    print(f"\n{'='*50}")
    print(f"Starting analysis at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")

    try:
        # 1. 데이터 수집
        print("[*] Collecting data from Binance...")
        collector = BinanceCollector(
            api_key=config.BINANCE_API_KEY,
            api_secret=config.BINANCE_API_SECRET
        )

        for symbol in config.SYMBOLS:
            print(f"  - Processing {symbol}...")
            data = collector.get_all_data(symbol)

            # 2. 데이터 분석
            print("[*] Analyzing data...")
            analyzer = OIAnalyzer()
            report = analyzer.generate_analysis_report(data)

            # 3. 결과 출력
            print(f"\n[*] Analysis Results for {symbol}:")
            print(f"  - Current Price: ${report['current_price']:,.2f}")
            print(f"  - Risk Score: {report['risk_score']}/100")
            print(f"  - Risk Level: {report['risk_level']}")

            metrics = report['metrics']
            if metrics.get('oi_surge_rate_24h') is not None:
                print(f"  - 24h OI Surge: {metrics['oi_surge_rate_24h']}%")
            if metrics.get('oi_to_marketcap_ratio') is not None:
                print(f"  - OI/Market Cap: {metrics['oi_to_marketcap_ratio']}")

            # 4. 텔레그램 전송 (위험도가 임계값 이상이거나 정기 리포트 시간)
            if report['risk_score'] >= config.ALERT_THRESHOLD_SCORE:
                print(f"\n[!] Risk score ({report['risk_score']}) exceeds threshold ({config.ALERT_THRESHOLD_SCORE})!")
                print("[*] Sending alert to Telegram...")
                bot = TelegramBot(
                    token=config.TELEGRAM_BOT_TOKEN,
                    chat_id=config.TELEGRAM_CHAT_ID
                )
                success = bot.send_report_sync(report)
                if success:
                    print("[+] Alert sent successfully!")
                else:
                    print("[-] Failed to send alert!")
            else:
                print(f"\n[+] Risk level is acceptable (Score: {report['risk_score']})")

    except Exception as e:
        print(f"\n[-] Error during analysis: {e}")
        import traceback
        traceback.print_exc()

    print(f"\n{'='*50}")
    print(f"Analysis completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}\n")


def send_daily_report():
    """하루에 한 번 정기 리포트를 전송하는 함수"""
    print(f"\n[*] Sending daily report...")

    try:
        collector = BinanceCollector(
            api_key=config.BINANCE_API_KEY,
            api_secret=config.BINANCE_API_SECRET
        )

        analyzer = OIAnalyzer()
        bot = TelegramBot(
            token=config.TELEGRAM_BOT_TOKEN,
            chat_id=config.TELEGRAM_CHAT_ID
        )

        for symbol in config.SYMBOLS:
            data = collector.get_all_data(symbol)
            report = analyzer.generate_analysis_report(data)
            bot.send_report_sync(report)

        print("[+] Daily report sent successfully!")

    except Exception as e:
        print(f"[-] Error sending daily report: {e}")


def main():
    """메인 함수"""
    print("""
    ===============================================
             OI-OI Bot - Starting Up
        Open Interest Monitoring System
    ===============================================
    """)

    print(f"[*] Configuration:")
    print(f"  - Monitoring symbols: {', '.join(config.SYMBOLS)}")
    print(f"  - Check interval: {config.CHECK_INTERVAL_HOURS} hours")
    print(f"  - Alert threshold: {config.ALERT_THRESHOLD_SCORE}/100")
    print(f"  - Telegram configured: {'YES' if config.TELEGRAM_BOT_TOKEN else 'NO'}")

    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        print("\n[!] WARNING: Telegram credentials not configured!")
        print("    Alerts will not be sent. Please configure .env file.")

    # 즉시 한 번 실행
    print("\n[*] Running initial analysis...")
    run_analysis()

    # 스케줄 설정
    print(f"\n[*] Setting up scheduler (every {config.CHECK_INTERVAL_HOURS} hours)...")
    schedule.every(config.CHECK_INTERVAL_HOURS).hours.do(run_analysis)

    # 매일 오전 9시에 정기 리포트 전송
    schedule.every().day.at("09:00").do(send_daily_report)

    print("[+] Scheduler started. Bot is now running...")
    print("    Press Ctrl+C to stop.\n")

    # 스케줄 실행
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # 1분마다 체크
    except KeyboardInterrupt:
        print("\n\n[!] Stopping OI-OI Bot...")
        print("Goodbye!\n")


if __name__ == "__main__":
    main()
