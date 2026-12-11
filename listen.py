"""client.listen() - a tiny built-in replacement for the pyromod package.

Why: the code only needs "wait for the next text message of this chat" (the verification setup in the admin panel).
The newest pyromod is set up differently (`from pyromod import Client`) than this code expects (`import pyromod.listen`),
so an unpinned `pip install pyromod` can break the start-up. This file has no extra dependency.

Usage (unchanged):   msg = await client.listen(chat_id=chat_id, filters=filters.text, timeout=300)
  - raises asyncio.TimeoutError when nobody answers in time
  - raises ListenCancelled when the user sends /cancel
"""
import asyncio

from pyrogram import Client, ContinuePropagation, StopPropagation
from pyrogram import filters as _filters
from pyrogram.handlers import MessageHandler


class ListenCancelled(Exception):
    """the user answered /cancel"""


_waiters: dict = {}          # chat_id -> [(future, user_id, filters), ...]


async def _listen(self, chat_id, filters=None, timeout=None, user_id=None):
    fut = asyncio.get_running_loop().create_future()
    item = (fut, user_id, filters)
    _waiters.setdefault(chat_id, []).append(item)
    try:
        message = await asyncio.wait_for(fut, timeout)
    finally:
        lst = _waiters.get(chat_id, [])
        if item in lst:
            lst.remove(item)
        if not lst:
            _waiters.pop(chat_id, None)
    text = (message.text or "").strip().lower()
    if text.split("@")[0] == "/cancel":
        raise ListenCancelled()
    return message


async def _on_message(client, message):
    """runs before every other handler: hands the message to whoever is waiting for it"""
    for fut, user_id, flt in list(_waiters.get(message.chat.id, [])):
        if fut.done():
            continue
        if user_id and (not message.from_user or message.from_user.id != user_id):
            continue
        if flt is not None:
            try:
                if not await flt(client, message):
                    continue
            except Exception:
                continue
        fut.set_result(message)
        raise StopPropagation               # the answer belongs to the question, not to the command handlers
    raise ContinuePropagation


_has_waiter = _filters.create(lambda _, __, m: bool(m.chat) and m.chat.id in _waiters)

Client.listen = _listen


def install(app) -> None:
    """call once with the Client (bot.py does it)"""
    app.add_handler(MessageHandler(_on_message, _has_waiter), group=-2)
