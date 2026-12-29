from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from dotenv import load_dotenv
import os
from aiogram.fsm.state import State, StatesGroup
import asyncio
from function.Data_Base import summa, create, print_name_columns, insert, set_limit, delete_last
dp = Dispatcher()
class main_class(StatesGroup):
    class Add(StatesGroup):
        choise = State()
    class Summa(StatesGroup):
        sum_cat = State()
    class Limit(StatesGroup):
        lim = State()

keyb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Добавить расход/доход', callback_data='add'), InlineKeyboardButton(text='Получить сумму', callback_data='summa')], [InlineKeyboardButton(text='Добавить лимит', callback_data='limit'), InlineKeyboardButton(text='Удалить последнюю запись', callback_data='del')]])
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer('Добро пожаловать, здесь вы можете записать собственные расходы и поступления, а также получить сумму', reply_markup=keyb)


@dp.message(main_class.Add.choise)
async def add(message: Message, keyboard, state: FSMContext):
    try:
        number = float(message.text.replace(',', '.'))
        await message.answer('Теперь выберете категорию', reply_markup=keyboard)
        await state.update_data(number = number)
    except ValueError:
        await message.answer('Введите число!')

@dp.message(main_class.Limit.lim)
async def set_lim(message: Message, keyboard, state: FSMContext):
    try:
        text = float(message.text.replace(',', '.'))
        await state.update_data(limit = text)
        await message.answer('Выберете категорию', reply_markup=keyboard)
    except ValueError:
        await message.answer('Введите число!')

@dp.callback_query(F.data)
async def button(callback: CallbackQuery, state: FSMContext, keyboard):
    await callback.message.delete()
    if callback.data not in ('add', 'summa', 'limit', 'del'):
        st = await state.get_state()
        if st == 'main_class.Add:choise':
            data = await state.get_data()
            result = await insert(callback.from_user.id, callback.data, data['number'])
            answer = 'Сумма успешно добавлена!'
            if result == 1:
                await callback.message.answer(f'{answer}')
            elif result == 2:
                await callback.message.answer(f'{answer} Но вы приближаетесь к лимиту')
            else:
                await callback.message.answer(f'{answer} Но вы превысили лимит')
        elif st == 'main_class.Summa:sum_cat':
            result = await summa(callback.data, callback.from_user.id)
            await callback.message.answer(f'Сумма по категории "{callback.data}" на сегодня: {result} рублей')
        else:
            data = await state.get_data()
            await set_limit(callback.from_user.id, callback.data, data['limit'])
            await callback.message.answer('Лимит установлен!')
        await state.clear()
        await callback.message.answer('Здесь вы можете записать собственные расходы и поступления, получить сумму, удалить последнюю запись или добавить лимит', reply_markup=keyb)
    else:
        if callback.data == 'add':
            await state.set_state(main_class.Add.choise)
            await callback.message.answer('Введите сумму расхода/дохода')
        elif callback.data == 'summa':
            await state.set_state(main_class.Summa.sum_cat)
            await callback.message.answer('Выберете категорию', reply_markup=keyboard)
        elif callback.data == 'limit':
            await state.set_state(main_class.Limit.lim)
            await callback.message.answer('Введите сумму для лимита')
        else:
            result = await delete_last(callback.from_user.id)
            if result:
                await callback.answer('Запись удалена!')
            else:
                await callback.answer('Записи отсутствуют', show_alert=True)
            await callback.message.answer('Здесь вы можете записать собственные расходы и поступления, получить сумму, удалить последнюю запись или добавить лимит', reply_markup=keyb)

async def main():
    load_dotenv('config.env')
    token = os.getenv('token')
    bot = Bot(token=token)
    await create()
    main_keyboard = await print_name_columns()
    dp['keyboard'] = main_keyboard
    await dp.start_polling(bot)

try:
    print('Бот запущен')
    asyncio.run(main())
except KeyboardInterrupt:
    print('Бот остановлен')