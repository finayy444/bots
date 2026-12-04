import asyncio
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message

router = Router()

class Form(StatesGroup):
    name = State()
    age = State()
    confirm = State()

@router.message(Command('start'))
async def start(message: Message, state: FSMContext):
    await state.set_state(Form.name)
    await message.answer('Как тебя зовут?')

@router.message(Command("cancel"), StateFilter('*'))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer('Отменено')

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
    await message.answer("Все верно? (Да или не)")

@router.message(Form.confirm, F.text.lower() == 'да')
async def process_confirm(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.answer(f"Готово - {data['name']}, {data['age']} лет")
    await state.clear()


@router.message(Form.confirm)
async def process_decline(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Для повторного заполнения напиши /start")

