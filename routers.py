import asyncio
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqltest import add_user, get_user


router = Router()

class Form(StatesGroup):
    name = State()
    age = State()
    confirm = State()

def inlinekb():
    inline_kb_list = [
        [
        InlineKeyboardButton(text = "Да", callback_data='yes'), 
        InlineKeyboardButton(text='Неа', callback_data='no'),
    ]]
    return InlineKeyboardMarkup(inline_keyboard=inline_kb_list)

@router.message(Command('start'))
async def start(message: Message, state: FSMContext):
    await state.set_state(Form.name)
    await message.answer('Как тебя зовут?')

@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer('Отменено')

@router.message(Command('me'))
async def info(message: Message):
    user = await get_user(message.from_user.id)
    if user is None:
        await message.answer("Вы пока не прошли регу")
        return
    await message.answer(f"Тебя зовут {user['name']} и тебе {user['age']} лет йоу")


@router.message(Form.name, F.text)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Form.age)
    await message.answer("Сколько тебе лет?")

@router.message(Form.age, F.text)
async def process_age(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Введи число")
        return
    await state.update_data(age=int(message.text))
    await state.set_state(Form.confirm)
    data = await state.get_data()
    await message.answer(f"{data['name']}, {data['age']} лет. Все верно?", reply_markup=inlinekb(),)

@router.callback_query(Form.confirm,F.data == "yes")
async def process_confirm(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await add_user(callback.from_user.id, data['name'], data['age'])
    await callback.message.answer(f"Готово - {data['name']}, {data['age']} лет\nЕсли забудешь, то пиши /me")
    await state.clear()
    await callback.answer()


@router.callback_query(Form.confirm, F.data =='no')
async def process_decline(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer("Для повторного заполнения напиши /start")
    await callback.answer()
