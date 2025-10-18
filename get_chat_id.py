"""
텔레그램 Chat ID 확인 스크립트
그룹이나 채널에 봇을 추가한 후 실행하세요
"""

import sys
import io
import asyncio

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import config
from telegram import Bot


async def get_updates():
    """봇이 받은 모든 업데이트를 확인하여 Chat ID를 찾습니다"""

    print("="*60)
    print("Telegram Chat ID Finder")
    print("="*60)

    if not config.TELEGRAM_BOT_TOKEN:
        print("\n[-] ERROR: TELEGRAM_BOT_TOKEN is not set!")
        return

    print(f"\n[*] Fetching updates from Telegram...")

    bot = Bot(token=config.TELEGRAM_BOT_TOKEN)

    try:
        updates = await bot.get_updates()

        if not updates:
            print("\n[-] No updates found!")
            print("\n    How to get Chat ID:")
            print("    1. Add the bot to a group/channel")
            print("    2. Send a message in the group/channel")
            print("    3. Run this script again")
            return

        print(f"\n[+] Found {len(updates)} update(s)\n")
        print("="*60)

        chats = {}
        for update in updates:
            if update.message:
                chat = update.message.chat
                chat_id = chat.id
                chat_title = chat.title or chat.first_name or "Unknown"
                chat_type = chat.type

                if chat_id not in chats:
                    chats[chat_id] = {
                        'title': chat_title,
                        'type': chat_type,
                        'username': chat.username or 'N/A'
                    }

        if not chats:
            print("[-] No chat information found in updates")
            return

        print("Available Chats:")
        print("-"*60)

        for chat_id, info in chats.items():
            print(f"\nChat Title: {info['title']}")
            print(f"Chat Type:  {info['type']}")
            print(f"Chat ID:    {chat_id}")
            if info['username'] != 'N/A':
                print(f"Username:   @{info['username']}")
            print("-"*60)

        print("\n[*] To use a chat, copy the Chat ID and paste it in .env file:")
        print("    TELEGRAM_CHAT_ID=<Chat ID>")
        print("\nNote: Group/Channel IDs are negative numbers (e.g., -1001234567890)")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n[-] Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(get_updates())
