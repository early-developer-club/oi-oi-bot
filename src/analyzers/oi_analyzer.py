from typing import Dict, Optional
from datetime import datetime
import config


class OIAnalyzer:
    """Open Interest 데이터를 분석하여 위험도를 평가하는 클래스"""

    def __init__(self):
        """OIAnalyzer 초기화"""
        pass

    def calculate_oi_surge_rate(self, oi_history: list) -> Optional[float]:
        """
        24시간 OI 증가율을 계산합니다.

        Args:
            oi_history: OI 히스토리 데이터 (최소 24개 항목)

        Returns:
            증가율 (%) 또는 None
        """
        if not oi_history or len(oi_history) < 2:
            return None

        try:
            latest_oi = oi_history[-1]['sum_open_interest_value']
            oldest_oi = oi_history[0]['sum_open_interest_value']

            if oldest_oi == 0:
                return None

            surge_rate = ((latest_oi - oldest_oi) / oldest_oi) * 100
            return round(surge_rate, 2)
        except (KeyError, IndexError, ZeroDivisionError) as e:
            print(f"Error calculating OI surge rate: {e}")
            return None

    def calculate_oi_to_marketcap(self, current_oi_value: float, market_cap: float) -> Optional[float]:
        """
        OI/시가총액 비율을 계산합니다.

        Args:
            current_oi_value: 현재 OI 금액 (USD)
            market_cap: 시가총액 (USD)

        Returns:
            OI/시가총액 비율 또는 None
        """
        if not market_cap or market_cap == 0:
            return None

        try:
            ratio = current_oi_value / market_cap
            return round(ratio, 4)
        except ZeroDivisionError:
            return None

    def analyze_metrics(self, data: Dict) -> Dict:
        """
        수집된 데이터를 분석하여 주요 지표를 계산합니다.

        Args:
            data: 수집된 종합 데이터

        Returns:
            분석 결과 딕셔너리
        """
        metrics = {
            'symbol': data.get('symbol'),
            'timestamp': data.get('timestamp'),
            'current_price': data.get('current_price'),
            'oi_surge_rate_24h': None,
            'oi_to_marketcap_ratio': None,
        }

        # OI 증가율 계산
        oi_history = data.get('oi_history_24h')
        if oi_history:
            metrics['oi_surge_rate_24h'] = self.calculate_oi_surge_rate(oi_history)

        # OI/시가총액 비율 계산
        current_oi = data.get('current_oi')
        market_cap = data.get('market_cap')

        if current_oi and market_cap:
            # OI 금액 계산 (OI * 현재가격)
            oi_value = current_oi['open_interest'] * data.get('current_price', 0)
            metrics['oi_to_marketcap_ratio'] = self.calculate_oi_to_marketcap(oi_value, market_cap)
            metrics['oi_value_usd'] = round(oi_value, 2)

        return metrics

    def calculate_risk_score(self, metrics: Dict) -> int:
        """
        분석 지표를 기반으로 위험도 점수(0-100)를 계산합니다.

        Args:
            metrics: 분석된 지표 데이터

        Returns:
            위험도 점수 (0-100)
        """
        score = 0

        # OI 증가율 점수 (최대 50점)
        oi_surge = metrics.get('oi_surge_rate_24h')
        if oi_surge is not None:
            if oi_surge >= 30:
                score += 50
            elif oi_surge >= 20:
                score += 40
            elif oi_surge >= config.OI_SURGE_THRESHOLD_24H:
                score += 30
            elif oi_surge >= 10:
                score += 20
            elif oi_surge >= 5:
                score += 10

        # OI/시가총액 비율 점수 (최대 50점)
        oi_ratio = metrics.get('oi_to_marketcap_ratio')
        if oi_ratio is not None:
            if oi_ratio >= config.OI_TO_MARKETCAP_CRITICAL:
                score += 50
            elif oi_ratio >= config.OI_TO_MARKETCAP_HIGH:
                score += 35
            elif oi_ratio >= 0.10:
                score += 20
            elif oi_ratio >= 0.05:
                score += 10

        return min(score, 100)

    def get_risk_level(self, score: int) -> str:
        """
        위험도 점수를 기반으로 위험 수준을 반환합니다.

        Args:
            score: 위험도 점수 (0-100)

        Returns:
            위험 수준 문자열
        """
        if score >= 80:
            return "CRITICAL"
        elif score >= 60:
            return "HIGH"
        elif score >= 40:
            return "MEDIUM"
        elif score >= 20:
            return "LOW"
        else:
            return "MINIMAL"

    def generate_analysis_report(self, data: Dict) -> Dict:
        """
        전체 분석 리포트를 생성합니다.

        Args:
            data: 수집된 종합 데이터

        Returns:
            분석 리포트 딕셔너리
        """
        metrics = self.analyze_metrics(data)
        risk_score = self.calculate_risk_score(metrics)
        risk_level = self.get_risk_level(risk_score)

        return {
            'symbol': metrics['symbol'],
            'timestamp': metrics['timestamp'],
            'current_price': metrics['current_price'],
            'metrics': metrics,
            'risk_score': risk_score,
            'risk_level': risk_level
        }
