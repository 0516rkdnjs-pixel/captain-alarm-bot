import os
from datetime import datetime

import discord
from discord.ext import tasks
import pytz

TOKEN = os.getenv("TOKEN")

CHANNEL_ID = 1506202875930345485
ROLE_ID = 1506204278392492142

intents = discord.Intents.default()
intents.guilds = True

client = discord.Client(intents=intents)

kst = pytz.timezone("Asia/Seoul")
sent_times = set()


@client.event
async def on_ready():
    print(f"{client.user} 로그인 완료!")
    print("혼돈의 투기장 알림 봇 시작!")

    channel = client.get_channel(CHANNEL_ID)
    if channel:
        await channel.send("✅ 혼돈의 투기장 알림 봇이 정상적으로 실행되었습니다!")
    else:
        print("채널을 찾지 못했습니다. 비공개 채널 권한을 확인하세요.")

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

        channel = client.get_channel(CHANNEL_ID)

        if channel is None:
            print("채널을 찾지 못했습니다. 봇이 비공개 채널 권한을 가지고 있는지 확인하세요.")
            return

        await channel.send(f"<@&{ROLE_ID}> 📢혼돈의 투기장 신청시간❗")
        sent_times.add(key)
        print(f"알림 전송 완료: {now}")


client.run(TOKEN)
