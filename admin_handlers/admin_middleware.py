import logging
from typing import Any, Awaitable, Callable, Dict, Iterable

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

logger = logging.getLogger(__name__)


class AdminMiddleware(BaseMiddleware):
    def __init__(self, admin_ids: int | Iterable[int]):
        if isinstance(admin_ids, int):
            self.admin_ids: set[int] = {admin_ids}
        else:
            self.admin_ids = {int(admin_id) for admin_id in admin_ids}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        user_id = user.id if user else None

        if user_id not in self.admin_ids:
            logger.warning("Попытка доступа в админку от user_id=%s", user_id)

            if isinstance(event, Message):
                await event.answer("⛔ У вас нет прав для выполнения этого действия.")
            elif isinstance(event, CallbackQuery):
                await event.answer("⛔ Недостаточно прав.", show_alert=True)

            return None

        return await handler(event, data)