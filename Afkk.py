import time
import datetime
from telethon import events

__commands__ = {
    "afk": "Включить режим АФК",
    "unafk": "Выключить режим АФК"
}

afk_data = {
    "is_afk": False,
    "reason": None,
    "gone_time": 0,
    "return_time": None,
    "answered_users": set()
}

def setup(client):
    print("[Module] AFK.py успешно загружен.")

    @client.on(events.NewMessage(pattern=r'\.afk ?(.*)', outgoing=True))
    async def afk_cmd(event):
        args = event.pattern_match.group(1).strip()
        reason = None
        time_val = None
        
        if args:
            parts = args.split(" ", 1)
            if len(parts) > 1:
                reason, time_val = parts
            else:
                reason = parts[0]

        afk_data["is_afk"] = True
        afk_data["reason"] = reason
        afk_data["gone_time"] = time.time()
        afk_data["return_time"] = time_val
        afk_data["answered_users"].clear()

        msg = "✋ <b>Сейчас я в AFK режиме</b>\n"
        msg += "👤 <b>Был в сети:</b> Только что\n"
        if time_val:
            msg += f"🎤 <b>Прийду в:</b> <b>{time_val}</b>\n"
        if reason:
            msg += f"⏰️ <b>Ушел по причине:</b> <i>{reason}</i>"
            
        await event.edit(f"😀 <b>AFK режим включен!</b>\n\nБот будет отвечать этим сообщением:\n\n{msg}", parse_mode='html')

    @client.on(events.NewMessage(pattern=r'\.unafk', outgoing=True))
    async def unafk_cmd(event):
        afk_data["is_afk"] = False
        afk_data["reason"] = None
        afk_data["return_time"] = None
        afk_data["answered_users"].clear()
        await event.edit("👤 <b>Больше не в режиме AFK.</b>", parse_mode='html')

    @client.on(events.NewMessage())
    async def afk_watcher(event):
        if not afk_data["is_afk"]:
            return
        if event.out:
            return

        me = await client.get_me()
        is_mentioned = event.mentioned
        is_pm = event.is_private
        
        if not (is_mentioned or is_pm):
            return

        sender = await event.get_sender()
        if sender.bot or sender.id == me.id or sender.id in afk_data["answered_users"]:
            return

        afk_data["answered_users"].add(sender.id)

        now = datetime.datetime.now().replace(microsecond=0)
        gone = datetime.datetime.fromtimestamp(afk_data["gone_time"]).replace(microsecond=0)
        diff = now - gone
        
        msg = "✋ <b>Сейчас я в AFK режиме</b>\n"
        msg += f"👤 <b>Был в сети:</b> {diff} назад\n"
        if afk_data["return_time"]:
            msg += f"🎤 <b>Прийду в:</b> <b>{afk_data['return_time']}</b>\n"
        if afk_data["reason"]:
            msg += f"⏰️ <b>Ушел по причине:</b> <i>{afk_data['reason']}</i>"

        await event.reply(msg, parse_mode='html')
