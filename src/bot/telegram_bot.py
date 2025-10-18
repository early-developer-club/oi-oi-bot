import asyncio
from typing import Dict
from datetime import datetime
from telegram import Bot
from telegram.error import TelegramError


class TelegramBot:
    """텔레그램 메시지 전송을 담당하는 클래스"""

    def __init__(self, token: str, chat_id: str):
        """
        Args:
            token: 텔레그램 봇 토큰
            chat_id: 메시지를 보낼 채팅 ID
        """
        self.bot = Bot(token=token)
        self.chat_id = chat_id

    def _format_value(self, value: float) -> str:
        """
        숫자를 축약된 형태로 포맷팅합니다 (예: 8.8B, 120M)

        Args:
            value: 포맷팅할 숫자

        Returns:
            축약된 문자열
        """
        if value >= 1_000_000_000:
            return f"${value / 1_000_000_000:.1f}B"
        elif value >= 1_000_000:
            return f"${value / 1_000_000:.1f}M"
        elif value >= 1_000:
            return f"${value / 1_000:.1f}K"
        else:
            return f"${value:.2f}"

    def format_report_message(self, report: Dict) -> str:
        """
        분석 리포트를 텔레그램 메시지 형식으로 포맷팅합니다.

        Args:
            report: 분석 리포트 딕셔너리

        Returns:
            포맷팅된 메시지 문자열
        """
        symbol = report.get('symbol', 'N/A')
        timestamp = report.get('timestamp', datetime.now())
        price = report.get('current_price', 0)
        risk_score = report.get('risk_score', 0)
        risk_level = report.get('risk_level', 'UNKNOWN')

        metrics = report.get('metrics', {})
        oi_surge = metrics.get('oi_surge_rate_24h', 'N/A')
        oi_ratio = metrics.get('oi_to_marketcap_ratio', 'N/A')
        oi_value = metrics.get('oi_value_usd', 'N/A')

        # OI Value 축약 포맷팅
        if oi_value != 'N/A':
            oi_value_formatted = self._format_value(oi_value)
        else:
            oi_value_formatted = 'N/A'

        # 위험도 레벨 한글 변환
        risk_level_kr = {
            'CRITICAL': '🔴 치명적',
            'HIGH': '🟠 높음',
            'MEDIUM': '🟡 보통',
            'LOW': '🟢 낮음',
            'MINIMAL': '⚪ 매우낮음'
        }.get(risk_level, risk_level)

        # 메시지 구성
        message = f"""
🤖 <b>OI-OI 봇 알림</b>

📊 <b>심볼:</b> {symbol}
💰 <b>현재가:</b> ${price:,.2f}
🕐 <b>시간:</b> {timestamp.strftime('%Y-%m-%d %H:%M:%S')}

━━━━━━━━━━━━━━━━━━━━
📈 <b>분석 지표</b>

<b>24시간 OI 증가율:</b> {oi_surge if oi_surge != 'N/A' else 'N/A'}%
<b>OI / 시가총액:</b> {oi_ratio if oi_ratio != 'N/A' else 'N/A'}
<b>OI 총액:</b> {oi_value_formatted}

━━━━━━━━━━━━━━━━━━━━
⚠️ <b>위험도 평가</b>

<b>위험도 점수:</b> {risk_score}/100
<b>위험도 수준:</b> {risk_level_kr}
"""

        # 위험도에 따른 추가 메시지
        if risk_score >= 80:
            message += "\n🚨 <b>긴급 경보!</b> 대규모 청산 위험 감지!"
        elif risk_score >= 60:
            message += "\n⚠️ <b>높은 위험!</b> 상당한 청산 위험이 있습니다."
        elif risk_score >= 40:
            message += "\n⚠️ 보통 수준의 위험이 감지되었습니다. 주의 깊게 모니터링하세요."

        return message

    async def send_message(self, text: str, parse_mode: str = 'HTML') -> bool:
        """
        텔레그램 메시지를 전송합니다.

        Args:
            text: 전송할 메시지 텍스트
            parse_mode: 메시지 파싱 모드 ('HTML', 'Markdown', None)

        Returns:
            전송 성공 여부
        """
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=text,
                parse_mode=parse_mode
            )
            print(f"Message sent successfully at {datetime.now()}")
            return True
        except TelegramError as e:
            print(f"Failed to send message: {e}")
            return False

    async def send_report(self, report: Dict) -> bool:
        """
        분석 리포트를 전송합니다.

        Args:
            report: 분석 리포트 딕셔너리

        Returns:
            전송 성공 여부
        """
        message = self.format_report_message(report)
        return await self.send_message(message)

    def send_report_sync(self, report: Dict) -> bool:
        """
        분석 리포트를 동기적으로 전송합니다 (스케줄러용).

        Args:
            report: 분석 리포트 딕셔너리

        Returns:
            전송 성공 여부
        """
        return asyncio.run(self.send_report(report))
