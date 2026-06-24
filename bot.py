import os
from datetime import datetime

import discord
from discord.ext import tasks
import pytz
from aiohttp import web

TOKEN = os.getenv("TOKEN")
PORT = int(os.getenv("PORT", 10000))

CHANNEL_ID = 1506203553872609291
ROLE_ID = 1506204278392492142

intents = discord.Intents.default()
intents.guilds = True

client = discord.Client(intents=intents)

kst = pytz.timezone("Asia/Seoul")
sent_times = set()


async def handle(request):
    return web.Response(text="Discord alarm bot is running!")


async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle)

    runner = web.AppRunner(app)
    await runner.setup()

    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()

    print(f"웹서버 실행 중: PORT {PORT}", flush=True)


@client.event
async def setup_hook():
    await start_web_server()


@client.event
async def on_ready():
    print(f"{client.user} 로그인 완료!", flush=True)
    print("혼돈의 투기장 알림 봇 시작!", flush=True)

    try:
        channel = await client.fetch_channel(CHANNEL_ID)
        print(f"채널 찾기 성공: {channel}", flush=True)

        await channel.send("✅ 혼돈의 투기장 알림 봇이 정상적으로 실행되었습니다!")
        print("테스트 메시지 전송 성공!", flush=True)

    except Exception as e:
        print(f"채널 테스트 메시지 전송 실패: {type(e).__name__} / {e}", flush=True)

    if not arena_alarm.is_running():
        arena_alarm.start()


@tasks.loop(minutes=1)
async def arena_alarm():
    now = datetime.now(kst)

    weekday = now.weekday()
    hour = now.hour
    minute = now.minute

    # 월=0, 수=2, 금=4, 일=6 / 00:00, 12:00, 19:00
    if weekday in [0, 2, 4, 6] and (hour, minute) in [(0, 0), (12, 0), (19, 0)]:
        key = (now.date(), hour, minute)

        if key in sent_times:
            return

        try:
            channel = await client.fetch_channel(CHANNEL_ID)
            await channel.send(f"<@&{ROLE_ID}> 📢혼돈의 투기장 신청시간❗")
            sent_times.add(key)
            print(f"알림 전송 완료: {now}", flush=True)

        except Exception as e:
            print(f"알림 전송 실패: {type(e).__name__} / {e}", flush=True)


client.run(TOKEN)
