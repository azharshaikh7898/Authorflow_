"""Optional Discord bot. Run with the API up: python discord_bot.py"""
import os

import discord
import httpx

API_URL = os.getenv("API_URL", "http://localhost:8000")
HEADERS = {"X-API-Key": os.environ["API_KEY"]}
CHANNEL_ID = int(os.environ["DISCORD_CHANNEL_ID"])  # only this channel is read

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = discord.Client(intents=intents)


@client.event
async def on_member_join(member):
    channel = client.get_channel(CHANNEL_ID)
    if channel:
        await channel.send(f"Welcome, {member.mention}! Ask your questions here.")


@client.event
async def on_message(message):
    if message.author.bot or message.channel.id != CHANNEL_ID or not message.content:
        return
    async with httpx.AsyncClient(timeout=60) as http:
        response = await http.post(f"{API_URL}/community/messages", headers=HEADERS, json={
            "external_user": str(message.author.id), "text": message.content[:4000],
            "channel": "discord"})
    if response.is_success:
        data = response.json()
        await message.reply(data["suggested_reply"] if data["auto_replied"]
                            else "Thanks, a team member will reply to you.")


client.run(os.environ["DISCORD_TOKEN"])
