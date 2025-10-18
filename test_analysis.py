"""
OI 분석 테스트 스크립트 (텔레그램 전송 없이 콘솔만)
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


def main():
    print("="*60)
    print("OI-OI Bot - Analysis Test (Console Only)")
    print("="*60)

    try:
        # 1. 데이터 수집
        print("\n[1/3] Collecting data from Binance...")
        print(f"      Symbol: {config.SYMBOLS[0]}")

        collector = BinanceCollector()
        data = collector.get_all_data(config.SYMBOLS[0])

        print(f"      Timestamp: {data['timestamp']}")
        print(f"      [+] Data collected successfully!")

        # 2. 데이터 확인
        print("\n[2/3] Checking collected data...")
        print(f"      Current Price: ${data['current_price']:,.2f}" if data['current_price'] else "      Current Price: N/A")

        if data['current_oi']:
            oi_btc = data['current_oi']['open_interest']
            print(f"      Current OI: {oi_btc:,.2f} BTC")

        if data['market_cap']:
            print(f"      Market Cap: ${data['market_cap']:,.0f}")

        if data['oi_history_24h']:
            print(f"      OI History: {len(data['oi_history_24h'])} data points")

        # 3. 분석 수행
        print("\n[3/3] Performing analysis...")
        analyzer = OIAnalyzer()
        report = analyzer.generate_analysis_report(data)

        print("\n" + "="*60)
        print("ANALYSIS RESULTS")
        print("="*60)
        print(f"Symbol:          {report['symbol']}")
        print(f"Current Price:   ${report['current_price']:,.2f}")
        print(f"Risk Score:      {report['risk_score']}/100")
        print(f"Risk Level:      {report['risk_level']}")
        print("-"*60)

        metrics = report['metrics']
        if metrics.get('oi_surge_rate_24h') is not None:
            surge = metrics['oi_surge_rate_24h']
            print(f"24h OI Surge:    {surge:+.2f}%")
        else:
            print(f"24h OI Surge:    N/A")

        if metrics.get('oi_to_marketcap_ratio') is not None:
            ratio = metrics['oi_to_marketcap_ratio']
            print(f"OI/Market Cap:   {ratio:.4f} ({ratio*100:.2f}%)")
        else:
            print(f"OI/Market Cap:   N/A")

        if metrics.get('oi_value_usd'):
            print(f"OI Value (USD):  ${metrics['oi_value_usd']:,.0f}")

        print("="*60)

        # 위험도 평가
        if report['risk_score'] >= 80:
            print("\n[!] CRITICAL: Extremely high liquidation risk!")
        elif report['risk_score'] >= 60:
            print("\n[!] HIGH RISK: Significant liquidation risk present.")
        elif report['risk_score'] >= 40:
            print("\n[*] MEDIUM: Moderate risk detected.")
        elif report['risk_score'] >= 20:
            print("\n[+] LOW: Minor risk detected.")
        else:
            print("\n[+] MINIMAL: Risk is very low.")

        print(f"\n[+] Analysis completed successfully!")
        print(f"    Alert threshold: {config.ALERT_THRESHOLD_SCORE}/100")

        if report['risk_score'] >= config.ALERT_THRESHOLD_SCORE:
            print(f"    [!] Would send Telegram alert (score >= {config.ALERT_THRESHOLD_SCORE})")
        else:
            print(f"    [+] No alert needed (score < {config.ALERT_THRESHOLD_SCORE})")

        print("\n" + "="*60 + "\n")

    except Exception as e:
        print(f"\n[-] Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
