import asyncio
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import database as db

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    db.register_user(message.from_user.id, message.from_user.username)
    await message.answer(
        f"Привет, {message.from_user.full_name}! 👋\n\n"
        "Я бот Семейное Древо. Добавь меня в группу, чтобы играть вместе с друзьями!\n"
        "Доступные команды:\n"
        "/profile — Посмотреть свой статус\n"
        "/marry — Предложить брак (ответом на сообщение человека)\n"
        "/divorce — Развестись"
    )

@dp.message(Command("profile"))
async def cmd_profile(message: types.Message):
    db.register_user(message.from_user.id, message.from_user.username)
    user_data = db.get_user(message.from_user.id)
    status = user_data[3] 
    
    if status == 'single':
        status_text = "Холост / Не замужем 🕊️"
    elif status == 'married':
        spouse_data = db.get_user(user_data[2])
        spouse_name = f"@{spouse_data[1]}" if spouse_data and spouse_data[1] else "кем-то (ник скрыт)"
        status_text = f"В браке с {spouse_name} ❤️"
    elif status == 'divorced':
        status_text = "В разводе 💔"
    else:
        status_text = "Неизвестно"

    await message.answer(f"👤 Ваш профиль:\nНик: @{message.from_user.username}\nСтатус: {status_text}")

@dp.message(Command("marry"))
async def cmd_marry(message: types.Message):
    if not message.reply_to_message:
        await message.answer("Эта команда должна быть ответом на сообщение человека, с которым вы хотите заключить брак!")
        return

    proposer = message.from_user
    proposed = message.reply_to_message.from_user

    if proposer.id == proposed.id:
        await message.answer("Нельзя жениться на самом себе! 😅")
        return

    db.register_user(proposer.id, proposer.username)
    db.register_user(proposed.id, proposed.username)

    user1 = db.get_user(proposer.id)
    user2 = db.get_user(proposed.id)

    if user1[3] == 'married' or user2[3] == 'married':
        await message.answer("Кто-то из вас уже состоит в браке! Сначала нужно развестись. 💍")
        return

    builder = InlineKeyboardBuilder()
    builder.button(text="Принять 💍", callback_data=f"accept_{proposer.id}_{proposed.id}")
    builder.button(text="Отклонить ❌", callback_data=f"decline_{proposer.id}_{proposed.id}")

    await message.answer(
        f"❤️ @{proposer.username} делает предложение @{proposed.username}!\n"
        f"@{proposed.username}, ты согласен(сна)?",
        reply_markup=builder.as_markup()
    )

@dp.callback_query(lambda c: c.data.startswith('accept_') or c.data.startswith('decline_'))
async def process_proposal_choice(callback_query: types.CallbackQuery):
    action, proposer_id, proposed_id = callback_query.data.split('_')
    proposer_id = int(proposer_id)
    proposed_id = int(proposed_id)

    if callback_query.from_user.id != proposed_id:
        await callback_query.answer("Это предложение сделано не вам! 👀", show_alert=True)
        return

    proposer_data = db.get_user(proposer_id)
    proposed_data = db.get_user(proposed_id)

    if action == 'accept':
        db.marry_users(proposer_id, proposed_id)
        await callback_query.message.edit_text(
            f"🎉 Поздравляем! @{proposer_data[1]} и @{proposed_data[1]} теперь в официальном браке! 🎉"
        )
    else:
        await callback_query.message.edit_text(
            f"💔 @{proposed_data[1]} отклонил(а) предложение от @{proposer_data[1]}."
        )
    await callback_query.answer()

@dp.message(Command("divorce"))
async def cmd_divorce(message: types.Message):
    db.register_user(message.from_user.id, message.from_user.username)
    user_data = db.get_user(message.from_user.id)

    if user_data[3] != 'married':
        await message.answer("Вы не состоите в браке, чтобы разводиться! 🤷‍♂️")
        return

    spouse_id = user_data[2]
    spouse_data = db.get_user(spouse_id)

    db.divorce_users(message.from_user.id, spouse_id)
    
    spouse_name = f"@{spouse_data[1]}" if spouse_data and spouse_data[1] else "бывшим партнером"
    await message.answer(f"💔 @{message.from_user.username} оформил(а) развод в одностороннем порядке с {spouse_name}.")

async def main():
    db.init_db()
    print("База данных готова. Бот успешно запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
