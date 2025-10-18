"""
텔레그램 봇 연결 테스트 스크립트
"""

import asyncio
import sys
import io

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import config
from telegram import Bot
from telegram.error import TelegramError


async def test_telegram_connection():
    """텔레그램 봇 연결을 테스트합니다."""

    print("="*50)
    print("Telegram Bot Connection Test")
    print("="*50)

    # 설정 확인
    print(f"\n[*] Checking configuration...")
    print(f"  - Token configured: {'YES' if config.TELEGRAM_BOT_TOKEN else 'NO'}")
    print(f"  - Chat ID configured: {'YES' if config.TELEGRAM_CHAT_ID else 'NO'}")

    if not config.TELEGRAM_BOT_TOKEN:
        print("\n[-] ERROR: TELEGRAM_BOT_TOKEN is not set in .env file!")
        return False

    if not config.TELEGRAM_CHAT_ID:
        print("\n[-] ERROR: TELEGRAM_CHAT_ID is not set in .env file!")
        return False

    # 봇 생성
    print(f"\n[*] Creating bot instance...")
    bot = Bot(token=config.TELEGRAM_BOT_TOKEN)

    try:
        # 봇 정보 가져오기
        print(f"[*] Getting bot info...")
        bot_info = await bot.get_me()
        print(f"[+] Bot info retrieved successfully!")
        print(f"  - Bot name: {bot_info.first_name}")
        print(f"  - Bot username: @{bot_info.username}")
        print(f"  - Bot ID: {bot_info.id}")

        # 테스트 메시지 전송
        print(f"\n[*] Sending test message to chat ID: {config.TELEGRAM_CHAT_ID}")
        test_message = """
<b>🤖 Telegram Bot Connection Test</b>

✅ Connection successful!
Your OI-OI Bot is configured correctly.

<i>This is a test message from your bot.</i>
"""

        await bot.send_message(
            chat_id=config.TELEGRAM_CHAT_ID,
            text=test_message,
            parse_mode='HTML'
        )

        print(f"[+] Test message sent successfully!")
        print(f"\n{'='*50}")
        print("✅ All tests passed!")
        print("Your Telegram bot is ready to use.")
        print(f"{'='*50}\n")

        return True

    except TelegramError as e:
        print(f"\n[-] Telegram Error: {e}")
        print("\nPossible issues:")
        print("  1. Invalid bot token")
        print("  2. Invalid chat ID")
        print("  3. Bot is blocked by the user")
        print("  4. No conversation started with the bot")
        print("\nPlease check your .env file configuration.")
        return False

    except Exception as e:
        print(f"\n[-] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(test_telegram_connection())
    sys.exit(0 if result else 1)
