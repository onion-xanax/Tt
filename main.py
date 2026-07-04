from email.mime.image import MIMEImage
import os
from matplotlib.pylab import set_state
import telebot
from telebot import types
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from pyCryptoPayAPI import pyCryptoPayAPI
import json
from datetime import datetime, timedelta
import requests
from requests.exceptions import RequestException
import time

subscribers = {} 
crypto = pyCryptoPayAPI(api_token="604656:AAoiXw9YIycZl1Z7rvYx41YtXNV0iSilSOo")
bot_token = '8758027648:AAHalapkmBlmFf5DuZ-i3Ev-pCKmMWmJEEI'
owner_id = 8846341940
bot = telebot.TeleBot(bot_token)
admins = [5606138180,7151464599,894300649 ]
report_theme = None
report_text = None

def load_users():
    try:
        with open('users.txt', 'r') as file:
            return [int(line.strip()) for line in file]
    except FileNotFoundError:
        return []

def save_user(user_id):
    users = load_users()
    if user_id not in users:
        users.append(user_id)
        with open('users.txt', 'w') as file:
            file.write('\n'.join(str(user) for user in users))


@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    if message.text == '/start':
        save_user(user_id)
    is_subscribed = False
    curr_time = datetime.now()
    try:
        with open('data.json', 'r') as json_file:
            data = json.load(json_file)
            sub = data['users'][f"{user_id}"]['subscribe']
            sub_date = datetime.strptime(sub, '%Y-%m-%d %H:%M:%S.%f')
            if sub_date > curr_time:
                is_subscribed = True
    except:
        pass

    if is_subscribed:
        user_username = message.from_user.username
        with open('data.json', 'r') as json_file:
            data = json.load(json_file)
            user_id_str = str(user_id)
            data['users'][user_id_str]['username'] = user_username
        with open('data.json', 'w') as json_file:
            json.dump(data, json_file, indent=4)
        mode_send = data['users'][f'{user_id}']['mode']
        photo_path = 'net.jpg'
        markup = telebot.types.InlineKeyboardMarkup(row_width=1)

        btn_report = telebot.types.InlineKeyboardButton(callback_data='reportt', text='Репортер')
        btn_account = telebot.types.InlineKeyboardButton(callback_data='account', text='Профиль')
        btn_menu_mail = telebot.types.InlineKeyboardButton(callback_data='mailmenu', text='Упр почтами')
        btn_add_mail = telebot.types.InlineKeyboardButton(callback_data='setupemail', text='Добавить почту')
        btn_dell_mail = telebot.types.InlineKeyboardButton(callback_data='delete_all_mails', text='Очистить почты')
        btn_list_mail = telebot.types.InlineKeyboardButton(callback_data='listmail', text='Мои почты')
        btn_info = telebot.types.InlineKeyboardButton(callback_data='info', text='Информация')

        markup.row(btn_report, btn_account)
        markup.add(btn_info)
        markup.row(btn_add_mail, btn_dell_mail)
        markup.add(btn_list_mail)

        with open(photo_path, 'rb') as photo:
            bot.send_photo(message.chat.id, photo,
                           caption=f'''`Добро пожаловать в бота ClassSnoser\nПодписка активна до {str(data['users'][f"{user_id}"]['subscribe']).split('.')[0]}\nКол-во активных юзеров: {len(load_users())}\nМетод почт: {mode_send}`''',
                           reply_markup=markup, parse_mode="Markdown")
    else:
        invoice = crypto.create_invoice(asset='USDT', amount=3)
        pay_url = invoice['pay_url']
        invoice_id = invoice['invoice_id']
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("Купить Подписку (3$)", url=pay_url))
        keyboard.add(types.InlineKeyboardButton("Проверить оплату", callback_data=f"check_status_{invoice_id}"))

        photo_path = 'net1.png'
        with open(photo_path, 'rb') as photo:
            bot.send_photo(message.chat.id, photo,
                           caption=f"Привествую!\nClass Snoser - уникальный сносер телеграм Акаунтов,Чатов,Ботов,Каналов\nЦена подписки  - 3$\nКанал с новостями: @tenmi_fladov\nЧтобы купить подписку, перейдите по ссылке ниже",
                           reply_markup=keyboard),
def handle_docs_photo(message):
    user_id = message.from_user.id
    file_info = bot.get_file(message.document.file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    with open(f'{user_id}.txt', 'wb') as new_file:
        new_file.write(downloaded_file)
    out = []
    time.sleep(1)
    with open(f'{user_id}.txt', 'r') as file:
        emails = [line.strip() for line in file if line.strip()]
        for x in emails:
            with open('data.json', 'r') as json_file:
                    data = json.load(json_file)
                    data["users"][f"{user_id}"]["sensers"].append(x)
            with open('data.json', 'w') as json_file:
                json.dump(data, json_file, indent=4)
    bot.reply_to(message, f"✅ Почты добавленны {len(emails)} шт!")
    time.sleep(1)
    os.remove(f'{user_id}.txt')
def handle_add_mail(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    user_message = message.text
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)

        if str(user_id) in data["users"]:
            if isinstance(data["users"][f"{user_id}"]["sensers"], list):              
                data["users"][f"{user_id}"]["sensers"].append(user_message)
                bot.send_message(chat_id, f"Почта добавлена: {user_message}")

                with open('data.json', 'w') as json_file:
                    json.dump(data, json_file, indent=4)
            else:
                bot.send_message(chat_id, "📞Ошибка в получение списка почт напишите в поддержку.")
        else:
            bot.send_message(chat_id, "Пользователь не найден.")


@bot.callback_query_handler(func=lambda call: call.data == "listmail")
def support(call):
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    user_id = user_id = call.from_user.id
    sensors = data["users"][f"{user_id}"]["sensers"]
    mails = "\n".join(sensors[0:150])
    count_sensers = len(sensors)
    if count_sensers >= 150:
        bot.send_message(call.message.chat.id, f"📬Ваши добавленные почты: {count_sensers}\n\n<code>Выше лимита для вывода >150</code>",
                        parse_mode='HTML')
    else:
        bot.send_message(call.message.chat.id, f"📬Ваши добавленные почты: {count_sensers}\nПоказаны первые 150 шт.\n\n<code>{mails}</code>",
                        parse_mode='HTML')


@bot.callback_query_handler(func=lambda call: call.data == "setupemail")
def support(call):
    keyboard = types.InlineKeyboardMarkup()
    btn_handle_docs_photo = types.InlineKeyboardButton(callback_data='handle_docs', text='TXT файл')
    btn_addmail = types.InlineKeyboardButton(callback_data='addmail', text='Вручную')
    btn_back = types.InlineKeyboardButton(callback_data='back', text='Назад')

    keyboard.row(btn_handle_docs_photo, btn_addmail)
    bot.send_message(call.message.chat.id, "<b>Выберите тип добовления</b>",
                     parse_mode='HTML', reply_markup=keyboard)

@bot.callback_query_handler(func=lambda call: call.data == "handle_docs")
def support(call):
    bot.send_message(call.message.chat.id, "📬<b>Пришлите файл с почтами\n\nПочты должны быть каждая с новой строки, и в формате <code>почта:пароль</code>!</b>",
                     parse_mode='HTML')
    bot.register_next_step_handler(call.message, handle_docs_photo)

@bot.callback_query_handler(func=lambda call: call.data == "addmail")
def support(call):
    bot.send_message(call.message.chat.id, "📬Введите почту в формате <b><code>почта:пароль</code></b>",
                     parse_mode='HTML')
    bot.register_next_step_handler(call.message, handle_add_mail) 


@bot.callback_query_handler(func=lambda c: c.data.startswith('check_status'))
def check_status(callback_query):
    invoice_id = callback_query.data.split('_')[2]
    old_invoice = crypto.get_invoices(invoice_ids=invoice_id)
    status_old_invoice = old_invoice['items'][0]['status']
    user_id = callback_query.from_user.id

    if status_old_invoice == "paid":
        user_username = callback_query.from_user.username
        bot.delete_message(chat_id=callback_query.message.chat.id, message_id=callback_query.message.message_id)
        bot.send_message(user_id, f"Спасибо за оплату!")
        with open('data.json', 'r') as json_file:
                    data = json.load(json_file)
        new_user_data = {
            "sensers": [],
            "mode": 'free',
            "subscribe": "",
            "user_name": user_username
        }
        user_id_str = str(user_id)
        data['users'][user_id_str] = new_user_data
        with open('data.json', 'w') as json_file:
            json.dump(data, json_file, indent=4)
        print("Пользователь добавлен:", user_id_str)
        update_subscription(user_id, 30)
        bot.send_message(user_id, "Подписка успешно активирована!")
    elif status_old_invoice == "active":
        bot.send_message(user_id, f"Вы не оплатили счет №{invoice_id}!")
    else:
        bot.send_message(user_id, f"Счет №{invoice_id} не найден.")


@bot.callback_query_handler(func=lambda call: call.data == "info")
def info(call):
    message_text = "☠️*Class Snoser* - `это бот в телеграм через которого вы можете сносить каналы врагов/террористов не выходя из приложения.`"

    keyboard = types.InlineKeyboardMarkup()
    btn_channel = types.InlineKeyboardButton(callback_data='channel', text=' Канал')
    btn_support = types.InlineKeyboardButton(callback_data='support', text='Поддержка')
    btn_support = types.InlineKeyboardButton(callback_data='setup_mode', text='FAQ ?')
    btn_back = types.InlineKeyboardButton(callback_data='back', text='Назад')

    keyboard.row(btn_channel, btn_support)
    keyboard.row(btn_back)

    bot.send_message(call.message.chat.id, message_text, reply_markup=keyboard, parse_mode="Markdown")

    @bot.callback_query_handler(func=lambda call: call.data == "setup_mode")
    def channel(call):
        markup = telebot.types.InlineKeyboardMarkup()
        btn_account = telebot.types.InlineKeyboardButton(callback_data='account', text='Профиль')
        markup.add(btn_account)
        bot.send_message(call.message.chat.id,
                         'Вы можете самостоятельно добавить почты в главном меню но так же можете выбрать бесплатные почты от создателя\nВыбрать эти режимы и посмотреть можно в профиле',
                         reply_markup=markup)

    @bot.callback_query_handler(func=lambda call: call.data == "channel")
    def channel(call):
        markup = telebot.types.InlineKeyboardMarkup()
        btn_subscribe = telebot.types.InlineKeyboardButton(text='👉 Тыкни на меня 👈', url='https://t.me/nepexoDHuk_TENMI')
        markup.add(btn_subscribe)
        bot.send_message(call.message.chat.id, '📢 Новостной канал:', reply_markup=markup)

    @bot.callback_query_handler(func=lambda call: call.data == "support")
    def support(call):
        markup = telebot.types.InlineKeyboardMarkup()
        btn_subscribe = telebot.types.InlineKeyboardButton(text='👉 Тыкни на меня 👈', url='https://t.me/nepexoDHuk_TENMI')
        markup.add(btn_subscribe)
        bot.send_message(call.message.chat.id, '🔧 Тех. Поддержка', reply_markup=markup)

    @bot.callback_query_handler(func=lambda call: call.data == "back")
    def back(call):
        markup = telebot.types.InlineKeyboardMarkup(row_width=1)
        btn_report = telebot.types.InlineKeyboardButton(callback_data='reportt', text='Репортер')
        btn_account = telebot.types.InlineKeyboardButton(callback_data='account', text='Профиль')
        btn_add_mail = telebot.types.InlineKeyboardButton(callback_data='addmail', text='Добавить почту')
        btn_dell_mail = telebot.types.InlineKeyboardButton(callback_data='delete_all_mails', text='Очистить почты')
        btn_list_mail = telebot.types.InlineKeyboardButton(callback_data='listmail', text='Мои почты')
        btn_info = telebot.types.InlineKeyboardButton(callback_data='info', text='Информация')

        markup.row(btn_report, btn_account)
        markup.add(btn_info)
        markup.row(btn_add_mail, btn_dell_mail)
        markup.add(btn_list_mail)

        photo_path = 'net.jpg'
        with open(photo_path, 'rb') as photo:
            bot.send_photo(call.message.chat.id, photo, caption="🕸️Выберите действие:", reply_markup=markup)


def get_day_word(day):
    if day % 10 == 1 and day % 100 != 11:
        return "день"
    elif day % 10 in [2, 3, 4] and day % 100 not in [12, 13, 14]:
        return "дня"
    else:
        return "дней"


@bot.callback_query_handler(func=lambda call: call.data == "account")
def account(call):
    user_id = call.from_user.id
    user_username = call.from_user.username
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    subscribe = data['users'][f'{user_id}']['subscribe']
    subscribe_date = datetime.strptime(subscribe, "%Y-%m-%d %H:%M:%S.%f")
    days_left = subscribe_date - datetime.now()
    if subscribe_date > datetime.now():
        mode_send = data['users'][f'{user_id}']['mode']
        markup = telebot.types.InlineKeyboardMarkup(row_width=1)
        btn_custom_mails = telebot.types.InlineKeyboardButton(callback_data='own_mails', text='Cвои почты')
        btn_free_mails = telebot.types.InlineKeyboardButton(callback_data='free_mails', text='Фри почты')
        markup.add(btn_custom_mails, btn_free_mails)
        message = f'''💻 Профиль:

        📇 Данные: `{user_id} | @{user_username}`
        ⚙️ Режим почт: {mode_send}
        ⏳Осталось дней подписки: `{str(days_left).split('.')[0]}`
        🕰 Подписка до: `{str(subscribe).split('.')[0]}`
        '''

        bot.send_message(call.message.chat.id, message, parse_mode="Markdown",
                         reply_markup=markup)  
    else:
        invoice = crypto.create_invoice(asset='USDT', amount=3)
        pay_url = invoice['pay_url']
        invoice_id = invoice['invoice_id']
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("💲Купить Подписку (3$ 30days)", url=pay_url))
        keyboard.add(types.InlineKeyboardButton("⏳Проверить оплату", callback_data=f"check_status_{invoice_id}"))
        bot.send_message(call.message.chat.id, "❌Извините, но у вас нет активной подписки.", reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: call.data == "own_mails")
def support(call):
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    user_id = call.from_user.id
    user_id_str = str(user_id)
    data['users'][user_id_str]['mode'] = "own"
    with open('data.json', 'w') as json_file:
        json.dump(data, json_file, indent=4)
    bot.send_message(call.message.chat.id, "📬Режим почты выбран: own (свои почты)", parse_mode='HTML')


@bot.callback_query_handler(func=lambda call: call.data == "free_mails")
def support(call):
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    user_id = call.from_user.id
    user_id_str = str(user_id)
    data['users'][user_id_str]['mode'] = "free"
    with open('data.json', 'w') as json_file:
        json.dump(data, json_file, indent=4)
    bot.send_message(call.message.chat.id, "📬Режим почты выбран: free (общедоступные почты от создателя)",
                     parse_mode='HTML')


def update_subscription(user_id, days):
    current_date = datetime.now()
    new_expiration_date = current_date + timedelta(days=days)
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    user_id_str = str(user_id)
    data['users'][user_id_str]['subscribe'] = f"{new_expiration_date}"
    with open('data.json', 'w') as json_file:
        json.dump(data, json_file, indent=4)


def add_subscribes_days(user_id, days):
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    user_id_str = str(user_id)
    subscribe = data['users'][f'{user_id}']['subscribe']
    subscribe_date = datetime.strptime(subscribe, "%Y-%m-%d %H:%M:%S.%f")
    new_expiration_date = subscribe_date + timedelta(days=days)
    data['users'][user_id_str]['subscribe'] = f"{new_expiration_date}"
    with open('data.json', 'w') as json_file:
        json.dump(data, json_file, indent=4)


@bot.message_handler(commands=['admin'])
def admin_command(message):
    user_id = message.from_user.id
    if user_id in admins:
        with open('data.json', 'r') as json_file:
            data = json.load(json_file)
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        keyboard.add(types.InlineKeyboardButton('Рассылка', callback_data='mailing_adminpanel'))
        keyboard.add(types.InlineKeyboardButton('Выдать сабку', callback_data='giving_sub_adminpanel'))
        keyboard.add(types.InlineKeyboardButton('Продлить сабку', callback_data='extaccess_adminpanel'))
        keyboard.add(types.InlineKeyboardButton('Забрать сабку', callback_data='remove_subscribe'))
        keyboard.add(types.InlineKeyboardButton('Доб. фри почты', callback_data='add_free_mail'))
        keyboard.add(types.InlineKeyboardButton('Юзеры', callback_data='user_bot_subscribers'))
        count_users = len(data["users"])
        bot.send_message(user_id,
                         f"☀️ <b>Добро пожаловать в админ панель!</b>\n\n👤 Всего пользователей: <code>{len(load_users())}</code>\n👤 Премиум пользователей: <code>{count_users}</code>\n👤 Администраторов пользователей: <code>{len(admins)}</code>",
                         parse_mode='HTML', reply_markup=keyboard)
    else:
        bot.send_message(user_id, "❌ Вы не администратор!")


@bot.callback_query_handler(func=lambda call: call.data == "user_bot_subscribers")
def support(call):
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    usernames = [user_data.get("username", "Не указано") for user_data in data["users"].values()]
    user_ids = list(data["users"].keys())

    def send_active_subscribers_message(bot, call, user_ids, usernames):
        message = "Пользователи с активной подпиской:\n\n"
        for user_id, username in zip(user_ids, usernames):
            message += f"<code>{user_id} @{username}</code>\n"
        bot.send_message(call.message.chat.id, message, parse_mode='HTML')

    send_active_subscribers_message(bot, call, user_ids, usernames)


@bot.callback_query_handler(func=lambda call: call.data == "add_free_mail")
def support(call):
    bot.send_message(call.message.chat.id,
                     "Вы выбрали <b>Добавить почту в фри доступ</b>\nВведите почту в формате <b><code>почта:пароль</code></b>",
                     parse_mode='HTML')
    bot.register_next_step_handler(call.message, add_free_mail_subproc)


def add_free_mail_subproc(message):
    user_message = message.text
    with open('freesenders.json', 'r') as json_file:
        data = json.load(json_file)
        data["sensers"].append(user_message)
        with open('freesenders.json', 'w') as json_file:
            json.dump(data, json_file, indent=4)
    bot.send_message(message.from_user.id, f"Почта {user_message} добавлена в бесплатный доступ!", parse_mode='HTML')


@bot.callback_query_handler(func=lambda call: call.data == "remove_subscribe")
def support(call):
    bot.send_message(call.message.chat.id,
                     "Вы выбрали <b>забрать сабку</b>\nВведите id пользователя и количество дней пример <b><code>5606138180</code></b>",
                     parse_mode='HTML')
    bot.register_next_step_handler(call.message, remove_subscribe_subproc)


def remove_subscribe_subproc(message):
    command_parts = message.text.split()
    if len(command_parts) >= 0:
        try:
            user_id_to_demote = int(message.text.split()[0])
        except (IndexError, ValueError):
            bot.send_message(message.chat.id, "Неверный Айди")
            return
        with open('data.json', 'r') as json_file:
            data = json.load(json_file)
        user_id_str = str(user_id_to_demote)
        data['users'][user_id_str]['subscribe'] = f"{datetime.now()}"
        with open('data.json', 'w') as json_file:
            json.dump(data, json_file, indent=4)
        bot.send_message(user_id_to_demote,
                         f" ❌ | У вас Забрали Подписку!\nЕсли не согласны с решением, отпишите: @tenmi_fladov")
        bot.send_message(message.from_user.id, f"Вы забрали сабку у пользователя с ID {user_id_to_demote}!",
                         parse_mode='HTML')


@bot.callback_query_handler(func=lambda call: call.data == "extaccess_adminpanel")
def support(call):
    bot.send_message(call.message.chat.id,
                     "Вы выбрали <b>продление</b>\nВведите id пользователя и количество дней пример <b><code>5606138180 1</code></b>",
                     parse_mode='HTML')
    bot.register_next_step_handler(call.message, extaccess_sub_subproc)


def extaccess_sub_subproc(message):
    command_parts = message.text.split()
    if len(command_parts) >= 1:
        user_id = int(command_parts[0])
        days = int(command_parts[1])
        try:
            add_subscribes_days(user_id, days)
            bot.send_message(user_id, f"☀️Вам продлили подписку на {days} {get_day_word(int(days))}!")
            bot.send_message(message.from_user.id, f"Сабка продлена {user_id} на {days} {get_day_word(int(days))}!",
                             parse_mode='HTML')
        except:
            bot.send_message(message.from_user.id, f"Сначала выдайте подписку потом продлевайте", parse_mode='HTML')


@bot.callback_query_handler(func=lambda call: call.data == "giving_sub_adminpanel")
def support(call):
    bot.send_message(call.message.chat.id,
                     "Вы выбрали <b>выдачу сабки</b>\nВведите id пользователя и количество дней пример <b><code>5606138180 1</code></b>",
                     parse_mode='HTML')
    bot.register_next_step_handler(call.message, giving_sub_subproc)


def giving_sub_subproc(message):
    command_parts = message.text.split()
    if len(command_parts) >= 1:
        user_id = int(command_parts[0])
        days = int(command_parts[1])
        update_subscription(user_id, days)
        bot.send_message(user_id, f"☀️Вам выдали подписку на {days} {get_day_word(int(days))}!")
        bot.send_message(message.from_user.id, f"Сабка выдана {user_id} на {days} {get_day_word(int(days))}!",
                         parse_mode='HTML')


@bot.callback_query_handler(func=lambda call: call.data == 'mailing_adminpanel' and call.from_user.id in admins)
def mailing_callback(call):
    user_id = call.from_user.id
    bot.send_message(user_id, "📣 | Введите сообщение для рассылки")
    bot.register_next_step_handler(call.message, mailing_process)


def mailing_process(message):
    text = message.text
    users = load_users()
    sent_count = 0
    for user_id in users:
        try:
            bot.send_message(user_id, text)
            sent_count += 1
        except:
            pass
    bot.send_message(message.from_user.id,
                     f"📣 | <b>Рассылка завершена!</b>\n\nМы смогли отправить сообщение {sent_count}/{len(users)} пользователям!",
                     parse_mode='HTML')


@bot.message_handler(commands=['extaccess'])
def grant_subscription(message):
    if message.from_user.id == owner_id:
        try:
            command_parts = message.text.split()
            if len(command_parts) == 3:
                user_id = int(command_parts[1])
                days = int(command_parts[2])

                add_subscribes_days(user_id, days)
                bot.reply_to(message, f"Пользователю с ID {user_id} добавленно {days} дней к подписке!")
                bot.send_message(user_id, f" ✅ | Вам продлили подписку на {days} Дней!")

            else:
                bot.reply_to(message, "Неправильный формат команды. Используйте /extaccess user_id days")
        except Exception as e:
            bot.reply_to(message, f"Произошла ошибка: {e}")
    else:
        bot.reply_to(message, "У вас нет разрешения для выполнения этой команды!")


@bot.message_handler(commands=['givesub'])
def grant_subscription(message):
    if message.from_user.id == owner_id:
        try:
            command_parts = message.text.split()
            if len(command_parts) == 3:
                user_id = int(command_parts[1])
                days = int(command_parts[2])

                update_subscription(user_id, days)
                bot.reply_to(message, f"Пользователю с ID {user_id} предоставлена подписка на {days} дней!")
                bot.send_message(user_id, f" ✅ | Вам выдали подписку {days} Дней!")

            else:
                bot.reply_to(message, "Неправильный формат команды. Используйте /givesub user_id days")
        except Exception as e:
            bot.reply_to(message, f"Произошла ошибка: {e}")
    else:
        bot.reply_to(message, "У вас нет разрешения для выполнения этой команды!")


@bot.message_handler(commands=['register'])
def grant_subscription(message):
    if message.from_user.id in admins:
        try:
            command_parts = message.text.split()
            if len(command_parts) >= 0:
                user_username = message.from_user.username
                user_id = int(command_parts[1])
                with open('data.json', 'r') as json_file:
                    data = json.load(json_file)
                new_user_data = {
                    "sensers": [],
                    "mode": "free",
                    "subscribe": "",
                    "username": "example"
                }
                user_id_str = str(user_id)
                data['users'][user_id_str] = new_user_data
                with open('data.json', 'w') as json_file:
                    json.dump(data, json_file, indent=4)
                print("Пользователь зареган:", user_id_str)
                bot.reply_to(message, f"Пользователь с ID {user_id_str} добавлен в бд")
                bot.send_message(user_id, f" ✅ | Вам зарегистрировалли аккаунт!")
            else:
                bot.reply_to(message, "Неправильный формат команды. Используйте /register user_id")
        except Exception as e:
            bot.reply_to(message, f"Произошла ошибка: {e}")
    else:
        bot.reply_to(message, "У вас нет разрешения для выполнения этой команды!")


@bot.message_handler(commands=['demote'])
def demote_user(message):
    user_id = message.from_user.id
    if user_id in admins:
        try:
            user_id_to_demote = int(message.text.split()[1])
        except (IndexError, ValueError):
            bot.send_message(message.chat.id, "Неверный Айди")
            return
        with open('data.json', 'r') as json_file:
            data = json.load(json_file)
        user_id_str = str(user_id_to_demote)
        data['users'][user_id_str]['subscribe'] = f"{datetime.now()}"
        with open('data.json', 'w') as json_file:
            json.dump(data, json_file, indent=4)
        bot.send_message(message.chat.id,
                         f"Подписка у {user_id_to_demote} забрана ")
        bot.send_message(user_id_to_demote,
                         f" ❌ | У вас Забрали Подписку!\nЕсли не согласны с решением, отпишите: @tenmi_fladov")
    else:
        bot.send_message(user_id, "❌ Вы не администратор!")


@bot.callback_query_handler(func=lambda call: call.data == "reportt")
def report(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
        sub = data['users'][f"{user_id}"]['subscribe']
        sub_date = datetime.strptime(sub, '%Y-%m-%d %H:%M:%S.%f')
        curr_time = datetime.now()
        if sub_date > curr_time:
            markup = telebot.types.InlineKeyboardMarkup()
            btn_report_category = telebot.types.InlineKeyboardButton(callback_data=f'report', text='CНОС ПОЛЬЗОВАТЕЛЯ')
            btn_report_category1 = telebot.types.InlineKeyboardButton(callback_data=f'report', text='CНОС ГРУППЫ')
            btn_report_category2 = telebot.types.InlineKeyboardButton(callback_data=f'report', text='CНОС КАНАЛА')
            btn_report_category3 = telebot.types.InlineKeyboardButton(callback_data=f'report', text='CНОС БОТА')
            btn_report_category4 = telebot.types.InlineKeyboardButton(callback_data=f'my_text', text='CВОЙ ТЕКСТ')
            markup.add(btn_report_category1, btn_report_category2, btn_report_category3, btn_report_category4)
            markup.row(btn_report_category)
            bot.send_message(call.message.chat.id,
                             f"<b>CLASS SNOSER</b>\nChannel: @nepexoDHuk_TENMI\nDeveloper: @tenmi_fladov\nVersion: 1\nPrice: 3$ <s>5$</s>\n\nВыберите категорию для сноса:",
                             reply_markup=markup, parse_mode='HTML')
        else:
            invoice = crypto.create_invoice(asset='USDT', amount=3)
            pay_url = invoice['pay_url']
            invoice_id = invoice['invoice_id']
            keyboard = types.InlineKeyboardMarkup()
            keyboard.add(types.InlineKeyboardButton("Купить Подписку (3$ 30days)", url=pay_url))
            keyboard.add(types.InlineKeyboardButton("Проверить оплату", callback_data=f"check_status_{invoice_id}"))
            bot.send_message(chat_id, f"❌У вас нет подписки не обманывайте!❌", reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: call.data == "my_text")
def report_my_text(call):
    user_id = call.from_user.id
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    subscribe = data['users'][f'{user_id}']['subscribe']
    subscribe_date = datetime.strptime(subscribe, "%Y-%m-%d %H:%M:%S.%f")
    if subscribe_date > datetime.now():
        bot.send_message(call.message.chat.id, "Введите тему вашей жалобы")
        bot.register_next_step_handler(call.message, handle_report_theme, call.message.chat.id)
    else:
        invoice = crypto.create_invoice(asset='USDT', amount=3)
        pay_url = invoice['pay_url']
        invoice_id = invoice['invoice_id']
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("💲Купить Подписку (3$ 30days)", url=pay_url))
        keyboard.add(types.InlineKeyboardButton("⏳Проверить оплату", callback_data=f"check_status_{invoice_id}"))
        bot.send_message(call.message.chat.id, "❌Извините, но у вас нет активной подписки.", reply_markup=keyboard)


def handle_report_theme(message, chat_id):
    user_id = message.from_user.id
    report_theme = message.text
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    subscribe = data['users'][f'{user_id}']['subscribe']
    subscribe_date = datetime.strptime(subscribe, "%Y-%m-%d %H:%M:%S.%f")
    if subscribe_date > datetime.now():
        bot.send_message(message.chat.id, "Введите текст вашей жалобы")
        bot.register_next_step_handler(message, handle_report_text, report_theme, chat_id)
    else:
        invoice = crypto.create_invoice(asset='USDT', amount=3)
        pay_url = invoice['pay_url']
        invoice_id = invoice['invoice_id']
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("💲Купить Подписку (3$ 30days)", url=pay_url))
        keyboard.add(types.InlineKeyboardButton("⏳Проверить оплату", callback_data=f"check_status_{invoice_id}"))
        bot.send_message(message.chat.id, "❌Извините, но у вас нет активной подписки.", reply_markup=keyboard)


def handle_report_text(message, report_theme, chat_id):
    user_id = message.from_user.id
    report_text = message.text
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    subscribe = data['users'][f'{user_id}']['subscribe']
    subscribe_date = datetime.strptime(subscribe, "%Y-%m-%d %H:%M:%S.%f")
    if subscribe_date > datetime.now():
        recipient = ['stopCA@telegram.org', 'dmca@telegram.org', 'abuse@telegram.org', 'sticker@telegram.org',
                     'support@telegram.org']
        with open('data.json', 'r') as json_file:
            data = json.load(json_file)
        print(f'{user_id}')
        mode_send = data['users'][f'{user_id}']['mode']
        sent_messages = 0
        failed_messages = 0
        if mode_send == 'own':
            sensers = data["users"][f"{user_id}"]["sensers"]
            count_sensers = len(sensers)
            bot.send_message(chat_id, f"✅Начато!"
                                      f"\n🤝Кол-во своих почт: {count_sensers}")
            for email in sensers:
                for receiver in recipient:
                    domain_email, password = email.split(":")
                    try:
                        send_email_text(receiver, domain_email, password, report_theme, report_text, user_id, chat_id)
                        sent_messages += 1
                    except Exception as e:
                        remove = []
                        remove = remove.append(f"{domain_email}:{password}")
                        failed_messages += 1
            bot.send_message(chat_id, f"✅Отправленные письма успешно доставленны {sent_messages} шт.\n"
                                      f"❌Возникла ошибка с: {failed_messages} шт. ❌")
            try:
                for x in remove:
                    remove_email(user_id, x)
            except:
                pass
            sent_messages = 0
            failed_messages = 0
        elif mode_send == 'free':
            with open('freesenders.json', 'r') as json_file:
                freemail = json.load(json_file)
                sensers = freemail["sensers"]
                mails = "\n".join(sensers)
                count_sensers = len(sensers)
                bot.send_message(chat_id, f"✅Начато!"
                                          f"\n🤝Кол-во бесплатных почт от создателя: {count_sensers}")
                for email in sensers:
                    for receiver in recipient:
                        domain_email, password = email.split(":")
                        try:
                            send_email_text(receiver, domain_email, password, report_theme, report_text, user_id,
                                            chat_id)

                            sent_messages += 1
                        except Exception as e:
                            remove = []
                            remove = remove.append(f"{domain_email}:{password}")
                            failed_messages += 1
                bot.send_message(chat_id, f"✅Отправленные письма успешно доставленны {sent_messages} шт.\n"
                                          f"❌Возникла ошибка с: {failed_messages} шт. ❌")
                try:
                    for x in remove:
                        remove_email(user_id, x)
                except:
                    pass
                sent_messages = 0
                failed_messages = 0
    else:
        invoice = crypto.create_invoice(asset='USDT', amount=3)
        pay_url = invoice['pay_url']
        invoice_id = invoice['invoice_id']
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("💲Купить Подписку (3$ 30days)", url=pay_url))
        keyboard.add(types.InlineKeyboardButton("⏳Проверить оплату", callback_data=f"check_status_{invoice_id}"))
        bot.send_message(message.chat.id, "❌Извините, но у вас нет активной подписки.", reply_markup=keyboard)
        
@bot.callback_query_handler(func=lambda call: call.data == "delete_all_mails")
def delete_all_mails(call):
    user_id = call.from_user.id
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)

    if str(user_id) in data["users"]:
        sensors = data["users"][f"{user_id}"]["sensers"]
        if sensors:
            data["users"][f"{user_id}"]["sensers"] = []
            with open('data.json', 'w') as json_file:
                json.dump(data, json_file, indent=4)
            bot.send_message(call.message.chat.id, "Все почты были удалены.")
        else:
            bot.send_message(call.message.chat.id, "У вас нет добавленных почт.")
    else:
        bot.send_message(call.message.chat.id, "Пользователь не найден.")


@bot.callback_query_handler(func=lambda call: call.data == "report")
def report(call):
    user_id = call.from_user.id
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    subscribe = data['users'][f'{user_id}']['subscribe']
    subscribe_date = datetime.strptime(subscribe, "%Y-%m-%d %H:%M:%S.%f")
    if subscribe_date > datetime.now():
        markup = telebot.types.InlineKeyboardMarkup()
        for i, subject in enumerate(subjects):
            btn_report_type = telebot.types.InlineKeyboardButton(callback_data=f'report_type_{i}', text=subject)
            markup.add(btn_report_type)
    else:
        invoice = crypto.create_invoice(asset='USDT', amount=3)
        pay_url = invoice['pay_url']
        invoice_id = invoice['invoice_id']
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("💲Купить Подписку (3$ 30days)", url=pay_url))
        keyboard.add(types.InlineKeyboardButton("⏳Проверить оплату", callback_data=f"check_status_{invoice_id}"))
        bot.send_message(call.message.chat.id, "❌Извините, но у вас нет активной подписки.", reply_markup=keyboard)

    bot.send_message(call.message.chat.id, "Выберите тип жалобы:", reply_markup=markup, parse_mode='HTML')


sent_messages = 0
failed_messages = 0


@bot.callback_query_handler(func=lambda call: call.data.startswith("report_type"))
def report_type_selected(call):
    user_id = call.from_user.id
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    subscribe = data['users'][f'{user_id}']['subscribe']
    subscribe_date = datetime.strptime(subscribe, "%Y-%m-%d %H:%M:%S.%f")
    if subscribe_date > datetime.now():
        try:
            report_type_index = int(call.data.split("_")[2])
            report_type = subjects[report_type_index]
            bot.send_message(call.message.chat.id, f"Вы выбрали тип жалобы: {report_type}")
            bot.send_message(call.message.chat.id,
                             "Теперь отправьте ссылку на нарушающий канал:\nЕсли вы не отправите ссыку на канал в формате https://t.me/ \nТо бот не отправит сообщения на почту")

            subscribers[call.message.chat.id] = {"report_type": report_type}
            bot.register_next_step_handler(call.message, handle_report_link)



        except (IndexError, ValueError) as e:
            bot.send_message(call.message.chat.id, "Произошла ошибка. Пожалуйста, выберите тип жалобы снова.")
    else:
        invoice = crypto.create_invoice(asset='USDT', amount=3)
        pay_url = invoice['pay_url']
        invoice_id = invoice['invoice_id']
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("💲Купить Подписку (3$ 30days)", url=pay_url))
        keyboard.add(types.InlineKeyboardButton("⏳Проверить оплату", callback_data=f"check_status_{invoice_id}"))
        bot.send_message(call.message.chat.id, "❌Извините, но у вас нет активной подписки.", reply_markup=keyboard)


def handle_report_link(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
        sub = data['users'][f"{user_id}"]['subscribe']
        sub_date = datetime.strptime(sub, '%Y-%m-%d %H:%M:%S.%f')
        curr_time = datetime.now()
        if sub_date > curr_time:
            global sent_messages, failed_messages
            chat_id = message.chat.id
            user_id = message.from_user.id
            link = message.text
            if 'https://t.me/' in link:
                report_type = subscribers[chat_id]["report_type"]

                if report_type == 'ДЕАНОН':
                    text = f" Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nканале, нарушающем правила площадки.\n{link}\nНарушения:\nЛичная информация. В канале сливаются базы данных с личной информацией\nо пользователях/деаноны.Ниже прикрепляю доказательства:\nНиже прикрепляю доказательства: Ссылка на посты/пост"
                elif report_type == 'СВАТИНГ':
                    text = f"Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nканале, нарушающем правила площадки.\n{link}\nНарушения:\nДанные администраторы канала занимаются Сватингом людей в Интернете\nо пользователях/деаноны.Ниже прикрепляю доказательства:\nНиже прикрепляю доказательства: Ссылка на посты/пост"
                elif report_type == 'РАСПРАВЫ':
                    text = f"Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nканале, нарушающем правила площадки.\n{link}\nНарушения:\nРасправы\nНиже прикрепляю доказательства: Ссылка на посты/пост"
                elif report_type == 'ПОРНО':
                    text = f"Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nканале, нарушающем правила площадки.\n{link}\nНарушения:\nПорнография\nНиже прикрепляю доказательства: Ссылка на посты/пост"
                elif report_type == 'НАКРУТКА':
                    text = f"Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nканале, нарушающем правила площадки.\n{link}\nНарушения:\nВладелец канала сделал себе не настоящих подписчиков, что называется накруткой людей\nНиже прикрепляю доказательства: Ссылка на посты/пост"
                elif report_type == 'СНОС ПРАЙСА':
                    text = f"Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nканале, нарушающем правила площадки.\n{link}\nНарушения:\nДанный человек продает в своем канале незаконные услуги, а именно:\nДеонимизация личности\nСватинг личности\nПродажа мануалов по Деонимизации, Сватингу\nНиже прикрепляю доказательства: Ссылка на посты/пост\nПрошу заблокировать данный Телеграм Канал"
                elif report_type == 'НАРК0ТИКИ':
                    text = f"Уважаемая поддержка, в вашем мессенджере Telegram я обнаружил канал, который, судя по всему, занимается незаконной продажей наркотических веществ. сыллка этого канала - {link}. Убедительно прошу вас рассмотреть этот вопрос и принять соответствующие меры по блокировке данного канала."
                    text1 = f'Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nканале, нарушающем правила площадки.\n{link}\nНарушения:\nДанный канал продает в наркотические вещества\nПрошу заблокировать данный Телеграм Канал'
                elif report_type == 'СНОС АКАУНТА ЗА ВИРТ НОМЕР':
                    text = f'Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nакаунте, нарушающем правила площадки.\n{link}\nНарушения:\nДанный акаунт сидит не с основного номера телефона\nА с Виртуального, как говорит он сам\nПрошу заблокировать данный Телеграм Акаунт'
                elif report_type == 'СНОС АКАУНТА ЗА ДЕАНОН/СВАТ':
                    text = f'Здравствуйте, данный телеграмм аккаунт: {link}\nПродает услуги деанонизации личности и сваттинг'
                else:
                    text = f"Здравствуйте, уважаемая поддержка Telegram. Я бы хотел вам сообщить о\nканале, нарушающем правила площадки.\n{link}\nНарушения: Неизвестный тип жалобы\nНиже прикрепляю доказательства: Ссылка на посты/пост"

                recipient = ['stopCA@telegram.org', 'dmca@telegram.org', 'abuse@telegram.org', 'sticker@telegram.org',
                             'support@telegram.org']
                subject = report_type
                with open('data.json', 'r') as json_file:
                    data = json.load(json_file)
                print(f'{user_id}')
                mode_send = data['users'][f'{user_id}']['mode']
                if mode_send == 'own':
                    sensers = data["users"][f"{user_id}"]["sensers"]
                    count_sensers = len(sensers)
                    bot.send_message(chat_id, f"✅Начато!"
                                                f"\n🤝Кол-во своих почт: {count_sensers}")
                    for email in sensers:
                        for receiver in recipient:
                            domain_email, password = email.split(":")
                            try:
                                send_email(receiver, domain_email, password, subject, text, user_id, chat_id)
                                sent_messages += 1
                            except Exception as e:
                                remove = []
                                remove = remove.append(f"{domain_email}:{password}")
                                failed_messages += 1
                    bot.send_message(chat_id, f"✅Отправленные письма успешно доставленны {sent_messages} шт.\n"
                                              f"❌Возникла ошибка с: {failed_messages} шт. ❌")
                    try:
                        for x in remove:
                            remove_email(user_id, x)
                    except:
                        pass
                    sent_messages = 0
                    failed_messages = 0
                elif mode_send == 'free':
                    with open('freesenders.json', 'r') as json_file:
                        freemail = json.load(json_file)
                        sensers = freemail["sensers"]
                        mails = "\n".join(sensers)
                        count_sensers = len(sensers)
                        bot.send_message(chat_id, f"✅Начато!"
                                                  f"\n🤝Кол-во бесплытных почт от создателя: {count_sensers}")
                        for email in sensers:
                            for receiver in recipient:
                                domain_email, password = email.split(":")
                                try:
                                    send_email(receiver, domain_email, password, subject, text, user_id, chat_id)
                                    sent_messages += 1
                                except Exception as e:
                                    remove = []
                                    remove = remove.append(f"{domain_email}:{password}")
                                    failed_messages += 1
                        bot.send_message(chat_id, f"✅Отправленные письма успешно доставленны {sent_messages} шт.\n"
                                                  f"❌Возникла ошибка с: {failed_messages} шт. ❌")
                        try:
                            for x in remove:
                                remove_email(user_id, x)
                        except:
                            pass
                        sent_messages = 0
                        failed_messages = 0
            else:
                bot.send_message(chat_id,
                                 f"❌<b>Неправильно указана ссылка она должна начинаться на <u>https://t.me/</u></b> ❌",
                                 parse_mode='HTML')
        else:
            invoice = crypto.create_invoice(asset='USDT', amount=3)
            pay_url = invoice['pay_url']
            invoice_id = invoice['invoice_id']
            keyboard = types.InlineKeyboardMarkup()
            keyboard.add(types.InlineKeyboardButton("Купить Подписку (3$ 30days)", url=pay_url))
            keyboard.add(types.InlineKeyboardButton("Проверить оплату", callback_data=f"check_status_{invoice_id}"))
            bot.send_message(chat_id, f"❌У вас нет подписки не обманывайте!❌", reply_markup=keyboard)
            

def send_emails(chat_id, recipient, subject, text, user_id, sensers, mode_send):
    sent_messages = 0
    failed_messages = 0
    remove = []

    if mode_send == 'own':
        count_sensers = len(sensers)
        bot.send_message(chat_id, f"✅Начато!\n🤝Кол-во своих почт: {count_sensers}")
        for email in sensers:
            for receiver in recipient:
                domain_email, password = email.split(":")
                try:
                    send_email(receiver, domain_email, password, subject, text, user_id, chat_id)
                    sent_messages += 1
                except Exception as e:
                    remove.append(f"{domain_email}:{password}")
                    failed_messages += 1
    elif mode_send == 'free':
        count_sensers = len(sensers)
        bot.send_message(chat_id, f"✅Начато!\n🤝Кол-во бесплытных почт от создателя: {count_sensers}")
        for email in sensers:
            for receiver in recipient:
                domain_email, password = email.split(":")
                try:
                    send_email(receiver, domain_email, password, subject, text, user_id, chat_id)
                    sent_messages += 1
                except Exception as e:
                    remove.append(f"{domain_email}:{password}")
                    failed_messages += 1

    bot.send_message(chat_id, f"✅Отправленные письма успешно доставленны {sent_messages} шт.\n"
                             f"❌Возникла ошибка с: {failed_messages} шт. ❌")

    try:
        for x in remove:
            remove_email(user_id, x)
    except:
        pass

def send_email(receiver, sender, password, subject, body, user_id, chat_id, ):
    service = None
    if '@gmail.com' in sender:
        service = 'gmail'
        smtp_server = 'smtp.gmail.com'
        smtp_port = 587
    elif '@outlook.com' in sender or '@hotmail.com' in sender or '@live.com' in sender:
        service = 'hotmail'
        smtp_server = 'smtp-mail.outlook.com'
        smtp_port = 587
    elif '@mail.ru' in sender:
        service = 'mail'
        smtp_server = 'smtp.mail.ru'
        smtp_port = 587

    if service is None:
        remove_email(user_id, f'{sender}:{password}')
        bot.send_message(chat_id, f"Неподдерживаемый почтовый сервис/пароль удалена почта: {sender}")
    with smtplib.SMTP(smtp_server, smtp_port) as smtp:
        smtp.starttls()
        smtp.login(sender, password)
        msg = MIMEMultipart()
        msg['Subject'] = "Жалоба"
        msg['From'] = sender
        msg['To'] = receiver
        msg.attach(MIMEText(body))
        try:
            smtp.send_message(msg)
        except:
            print(f"Не удалось отправить сообщение получателю {receiver} через {service}")
            return

def send_email_text(receiver, sender, password, subject, body, user_id, chat_id, ):
    service = None
    if '@gmail.com' in sender:
        service = 'gmail'
        smtp_server = 'smtp.gmail.com'
        smtp_port = 587
    elif '@outlook.com' in sender or '@hotmail.com' in sender or '@live.com' in sender:
        service = 'hotmail'
        smtp_server = 'smtp-mail.outlook.com'
        smtp_port = 587
    elif '@mail.ru' in sender:
        service = 'mail'
        smtp_server = 'smtp.mail.ru'
        smtp_port = 587

    if service is None:
        remove_email(user_id, f'{sender}:{password}')
        bot.send_message(chat_id, f"Неподдерживаемый почтовый сервис/пароль удалена почта: {sender}")
    with smtplib.SMTP(smtp_server, smtp_port) as smtp:
        smtp.starttls()
        smtp.login(sender, password)
        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg['From'] = sender
        msg['To'] = receiver
        msg.attach(MIMEText(body))
        try:
            smtp.send_message(msg)
        except:
            print(f"Не удалось отправить сообщение получателю {receiver} через {service}")
            return

def remove_email(user_id, email_to_remove):
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
    sensers = data["users"][f"{user_id}"]["sensers"]
    sensers.remove(email_to_remove)
    with open('data.json', 'w') as json_file:
        json.dump(data, json_file, indent=4)


subjects = [
    'ДЕАНОН',
    'СВАТИНГ',
    'РАСПРАВЫ',
    'ПОРНО',
    'НАКРУТКА',
    'СНОС ПРАЙСА',
    'НАРК0ТИКИ',
    'СНОС АКАУНТА ЗА ВИРТ НОМЕР',
    'СНОС АКАУНТА ЗА ДЕАНОН/СВАТ'
]


if __name__ == '__main__':
    while True:
        try:
            bot.polling(none_stop=False, interval=0, timeout=120)
        except requests.exceptions.ConnectionError as e:
            print(f"Ошибка сети: {e}")
            time.sleep(10)
        except RequestException as e:
            print(f"Ошибка запроса: {e}")
            time.sleep(10)
        except Exception as e:
            print(f"Ошибка: {e}")
            time.sleep(10)