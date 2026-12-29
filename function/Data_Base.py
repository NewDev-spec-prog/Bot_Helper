import aiosqlite
from dotenv import load_dotenv
from datetime import datetime, timezone
import sqlite3
from aiogram.utils.keyboard import InlineKeyboardBuilder
data_name = 'Bot.db'
async def create():
    async with aiosqlite.connect(data_name) as db:
        table1 = await db.execute('CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, Еда INTEGER DEFAULT 0, Транспорт INTEGER DEFAULT 0, Техника INTEGER DEFAULT 0, Непредвиденные INTEGER DEFAULT 0, Поступления INTEGER DEFAULT 0, Дата TEXT)')
        table2 = await db.execute('CREATE TABLE IF NOT EXISTS limits (user_id INTEGER, Еда INTEGER DEFAULT 0, Транспорт INTEGER DEFAULT 0, Техника INTEGER DEFAULT 0, Непредвиденные INTEGER DEFAULT 0, Поступления INTEGER DEFAULT 0, Дата TEXT DEFAULT None)')
        await db.commit()
        return table1, table2
async def insert(user: int, category: str, num: int):
    try:
        data = str(datetime.now(timezone.utc)).split(' ')[0]
        async with aiosqlite.connect(data_name) as db:
            await db.execute(f'INSERT INTO expenses (user_id, {category}, Дата) VALUES (?, ?, ?)', (user, num, data,))
            async with db.execute(f'SELECT {category} FROM limits WHERE user_id = ? AND Дата = ?', (user, data,)) as one:
                limit = await one.fetchone()
            async with db.execute(f'SELECT SUM({category}) FROM expenses WHERE user_id = ? AND Дата = ?', (user, data,)) as two:
                general = await two.fetchone()
            await db.commit()
            if limit and limit[-1] != 0 and general[-1]/limit[-1] > 0.5:
                if general[-1]/limit[-1] >= 1:
                    return 3
                else: 
                    return 2
            else:
                return 1
    except sqlite3.OperationalError:
        return None
async def summa(category: str, user):
    try:
        data = str(datetime.now(timezone.utc)).split(' ')[0]
        async with aiosqlite.connect(data_name) as db:
            async with db.execute(f'SELECT {category} FROM expenses WHERE user_id = ? AND Дата = ?', (user, data,)) as cursor:
                var = await cursor.fetchall()
                res = 0
                for i in var:
                    if i[-1]:
                        res += i[-1]
        return res
    except sqlite3.OperationalError:
        return None
async def print_name_columns():
    async with aiosqlite.connect(data_name) as db:
        async with db.execute('SELECT name FROM pragma_table_info("expenses")') as cursor:
            res = await cursor.fetchall()
            builder = InlineKeyboardBuilder()
            for i in res[2:-1]:
                builder.button(text=i[-1], callback_data=i[-1])
            builder.adjust(2)
            return builder.as_markup()
async def set_limit(user, category, num):
    async with aiosqlite.connect(data_name) as db:
        data = str(datetime.now(timezone.utc)).split(' ')[0]
        cursor = await db.execute('SELECT user_id FROM limits WHERE user_id = ?', (user,))
        res = await cursor.fetchone()
        if not res:
            await db.execute('INSERT INTO limits (user_id, Дата) VALUES (?, ?)', (user, data,))
        async with db.execute('SELECT Дата FROM limits WHERE user_id = ?', (user,)) as cursor:
            data_table = await cursor.fetchone()
        if data_table[-1] == data:
            await db.execute(f'UPDATE limits SET {category} = {num}, Дата = ? WHERE user_id = ?', (data, user,))
        else:
            await db.execute('DELETE FROM limits WHERE user_id = ?', (user,))
            await db.execute(f'INSERT INTO limits (user_id, Дата, {category}) VALUES (?, ?, ?)', (user, data, num,))
        await db.commit()
async def delete_last(user):
    async with aiosqlite.connect(data_name) as db:
        async with db.execute(f'SELECT id FROM expenses WHERE user_id = ?', (user,)) as cursor:
            id_list = await cursor.fetchall()
        if id_list:
            await db.execute('DELETE FROM expenses WHERE id = ?', (id_list[-1][-1],))
            await db.commit()
            return 1
        else:
            return None