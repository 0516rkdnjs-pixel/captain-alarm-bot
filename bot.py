import discord
from discord.ext import tasks
from datetime import datetime
import pytz
import os

TOKEN = os.getenv("TOKEN")

# 네 서버 정보
CHANNEL_ID = 1506202875930345485
ROLE_ID = 1506204278392492142

intents = discord.Intents.default()
client = discord.Client(intents=intents)

kst = pytz.timezone("Asia/Seoul")

# 중복 전송 방지
sent_times = set()

@client.event
async def on_ready():
    print(f"{client.user} 로그인 완료!")
    print("혼돈의 투기장 알림 시작!")
    arena_alarm.start()


@tasks.loop(minutes=1)
async def arena_alarm():

    now = datetime.now(kst)

    weekday = now.weekday()
    hour = now.hour
    minute = now.minute

    # 월(0), 수(2), 금(4), 일(6)
    if weekday in [0, 2, 4, 6]:

        # 00:00 / 12:00 / 19:00
        if (hour, minute) in [
            (0, 0),
            (12, 0),
            (19, 0)
        ]:

            key = (now.date(), hour, minute)

            if key not in sent_times:

                channel = client.get_channel(CHANNEL_ID)

                if channel:

                    await channel.send(
                        f"<@&{ROLE_ID}> 📢혼돈의 투기장 신청시간❗"
                    )

                    print("알림 전송 완료!")

                sent_times.add(key)


client.run(TOKEN)
