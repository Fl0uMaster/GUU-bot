import telebot
import sys
from telebot import types
import json


bot = telebot.TeleBot('8122885271:AAFjMlftN6d9spZ-ysLQOLFT0o4QzS9vOL0')


def load_json(filename):
    try:
        with open(filename, 'r') as file:
            return json.load(file)
    except:
        return dict()
    

def save_json(filename, dict):
    try:
        with open(filename, 'w') as file:
            json.dump(dict, file)
    except:
        print(f'error loading {dict} data to {filename}')
        raise SystemError(1)

#INIT BEGINS

subjects = ['Микроэкономика',
            'Бухгалтерский учёт',
            'Основы проектного управления',
            'Прикладная математика',
            'Правоведение']



months = ['Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
admins = ['Adamqs_is_god', 'PashaD_D'] #поменять на айдишник в дальнейшем
month_to_number = {
    'Сентябрь': 9,
    'Октябрь': 10,
    'Ноябрь': 11,
    'Декабрь': 12
}

subj_contr = dict()
subj_contr['Микроэкономика'] = 'МЭ'
subj_contr['Бухгалтерский учёт'] = 'БУ'
subj_contr['Основы проектного управления'] = 'ОПУ'
subj_contr['Прикладная математика'] = 'ПМ'
subj_contr['Правоведение'] = 'ПРВ'


smd = load_json('data.json') #"ЗАЛИВАЕМ" ЛЕКЦИИ ПРИ ЗАПУСКЕ

print(smd)


def sgn(x):
    if x < 0:
        return -1
    if x > 0:
        return 1
    return 0


def smd_append(subj, month, date, message_tuple):
    if subj not in smd:
        smd[subj] = dict()

    if month not in smd[subj]:
        smd[subj][month] = dict()

    #if date not in smd[subj][month]:
    smd[subj][month][date] = message_tuple


def is_date(s):
    return True


for subj in subjects:
    if subj not in smd:
        smd[subj] = dict()

'''
dates = {}
dates['Сентябрь'] = ['16.09.2025']
dates['Октябрь'] = ['17.10.2025']
dates['Ноябрь'] = ['01.11.2025', '07.11.2025']
dates['Декабрь'] = ['12.12.2025']
'''

user_data = {}
stage_flag = 0

MSG = 0

def extra_shutdown():
    print(f'[ERROR] {type(e).__name__} : {e}')
    save_json('data.json', smd)
    raise SystemError(1)

#INIT ENDS

@bot.message_handler(commands=['start'])
def start(message):
    global stage_flag
    try:
        #bot.send_message(message.chat.id, 'Мендут! Короче, у меня есть записи лекций, которые ты пропустил, выбери нужную из них!😋 ')

        markup = types.InlineKeyboardMarkup()

        #markup.add(*subjects)
        markup.add(types.InlineKeyboardButton('user', callback_data='user'))
        print(admins, message.from_user.username, message.chat.id)
        #if message.from_user.username in admins:
            #markup.add('Панель админа')

        stage_flag = 1 # стадия выбора месяца
        bot.send_message(message.chat.id,
                        'Мендут! Короче, у меня есть записи лекций, которые ты пропустил, выбери нужную из них!😋', reply_markup=markup)
        
    except Exception as e:
        extra_shutdown()



@bot.message_handler(commands=['info'])
def info(message):
    try:
        bot.send_message(message.chat.id, ''
                                        'Привет, я бот, который хранит записи лекций твоего потока) Бот функционирует следующим образом:\n'+
                                            '1. /start\n'+
                                            '2. Выбери интересующий тебя предмет\n'+
                                            '3. Выбери период, в который была проведена лекция\n'+
                                            '4. Выбери дату лекции\n'+
                                            'Бот создали: @Adamqs_is_god и @PashaD_D, по вопросам и предложениям по боту отписывайте в ЛС\n')
    except Exception as e:
        extra_shutdown()



@bot.message_handler(content_types=['text', 'photo','document'])
def get_message(message):
    global user_data
    global stage_flag
    global MSG
    global smd
    try:
        if message.text == 'Назад':
            if abs(stage_flag) >= 2:
                stage_flag -= 2 * sgn(stage_flag)
            
        if message.text == 'На главную':
            stage_flag = 0

        if message.from_user.username in admins:
                if message.text == 'Панель админа':
                    stage_flag = -1
                elif message.text == 'Панель студента':
                    stage_flag = 0
            #bot.send_message(message.chat.id, 'Выбери предмет заебал')



        #ADMIN_PANEL
        if stage_flag == -1:
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #MSG = message
                
            markup.add(*subjects)
            #markup.add(*btns)
            markup.add('Панель студента')


            bot.send_message(message.chat.id,
                            'Выбери предмет',
                            reply_markup=markup)
            stage_flag = -2  # стадия выбора месяца админом
        elif stage_flag == -2:
            if message.text != "Назад" and message.text not in subjects:
                return

            if message.text in subjects:
                user_data['subj'] = message.text

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add(*months)

            markup.add('Назад')

            stage_flag = -3
            bot.send_message(message.chat.id,
                            'Выберите месяц:',
                            reply_markup=markup)
        elif stage_flag == -3:
            if message.text != "Назад" and message.text not in months:
                return

            if message.text in months:
                user_data['month'] = message.text

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #markup.add(*dates[user_data['month']])

            if (user_data['month'] in smd[user_data['subj']]):                    # 18.09.2025 18:58 
                markup.add(*(smd[user_data['subj']][user_data['month']].keys()))  # 18.09.2025 18:57
            markup.add('Назад')

            bot.send_message(message.chat.id,
                            'Выберите/Напишите дату:',
                            reply_markup=markup)
            stage_flag = -4 #финальная стадия
        elif stage_flag == -4:
            if message.text != "Назад" and not is_date(message.text):
                return

            print(message.text)

            user_data['date'] = message.text
            month_number = month_to_number[user_data['month']]

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add('Назад')

            bot.send_message(message.chat.id, f'Вы выбрали ДОБАВИТЬ лекцию {user_data["date"]}'
                                            f' по предмету: {user_data["subj"]}\n'
                                            'отправьте файл сюда:', reply_markup=markup)

            #lecture_message = smd[user_data['subj']][user_data['month']][user_data['date']]
            #bot.forward_message(chat_id=message.chat.id, from_chat_id=lecture_message.chat.id, message_id=lecture_message.id)
            stage_flag = -5 #the end
        elif stage_flag == -5:
            #добавляем новую лекцию наконец то
            smd_append(user_data['subj'], user_data['month'], user_data['date'], (message.chat.id, message.message_id))
            stage_flag = -6

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            markup.add('Назад')
            markup.add('На главную')
            bot.send_message(message.chat.id, 'Успешно загружено!', reply_markup=markup)

        #USER_PANEL
        if stage_flag == 0:
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)


            btns = []
            for el in subjects:
                btns.append(types.InlineKeyboardButton(el, callback_data=el))

            #markup.add(*subjects)
            markup.add(*btns)

            if message.from_user.username in admins:
                markup.add('Панель админа')

            stage_flag = 1  # стадия выбора месяца
            bot.send_message(message.chat.id,
                            'Мендут! Короче, у меня есть записи лекций, которые ты пропустил, выбери нужную из них!😋',
                            reply_markup=markup)

        elif stage_flag == 1:

            if message.text != "Назад" and message.text not in subjects:
                return

            if message.text in subjects:
                user_data['subj'] = message.text

            if smd[user_data['subj']] == dict():
                bot.send_message(message.chat.id, 'Еще нет лекций(((')
            else:
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                markup.add(*(smd[user_data['subj']].keys()))
                markup.add('Назад')
                print(*(smd[user_data['subj']].keys()))
                bot.send_message(message.chat.id,
                                'Выберите месяц:',
                                reply_markup=markup)
                stage_flag = 2 # стадия выбора даты
        elif stage_flag == 2:

            if message.text != "Назад" and message.text not in months:
                return

            if message.text in months:
                user_data['month'] = message.text

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            #markup.add(*dates[user_data['month']])
            markup.add(*(smd[user_data['subj']][user_data['month']].keys()))
            markup.add('Назад')

            bot.send_message(message.chat.id,
                            'Выберите дату:',
                            reply_markup=markup)
            stage_flag = 3 #финальная стадия
        elif stage_flag == 3:

            if message.text != "Назад" and not is_date(message.text):
                return

            if message.text in smd[user_data['subj']][user_data['month']]:
                user_data['date'] = message.text
                month_number = month_to_number[user_data['month']]

            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            
            markup.add('Назад')
            markup.add('На главную')


            lchat_id, lmsg_id = smd[user_data['subj']][user_data['month']][user_data['date']]
            
            bot.forward_message(chat_id=message.chat.id, from_chat_id=lchat_id, message_id=lmsg_id, protect_content=True)
            bot.send_message(message.chat.id, f'Вы выбрали лекцию {user_data["date"]}'
                                            f' по предмету: {user_data["subj"]}', reply_markup=markup)
            stage_flag = 4 #the end

            

            
            #доработать
    except Exception as e:
        extra_shutdown()
        

@bot.callback_query_handler(func=lambda call: call.data.startswith("admin"))
def get(call):
    words = call.data.split()

    #ULTRA GENIUS HACK

    reply_content = smd

    for el in words[1:]:
        if el not in reply_content:
            reply_content[el] = dict()
        reply_content = reply_content[el] # итерируюсь до нужного раздела





@bot.callback_query_handler(func=lambda call: call.data.startswith("user"))
def get(call):
    words = call.data.split('|')
    print(words)
    msg = call.message

    if len(words) == 4:
        subj, month, date = words[1:]
        print(subj, month, date)
        lchat_id, lmsg_id = smd[subj][month][date]


        bot.forward_message(chat_id=msg.chat.id, from_chat_id=lchat_id, message_id=lmsg_id, protect_content=True)

        #bot.delete_message(chat_id=msg.chat.id, message_id=msg.id)

        markup = types.InlineKeyboardMarkup()
        buttons = []
        buttons.append(types.InlineKeyboardButton('Назад', callback_data='|'.join(words[:-1])))
        buttons.append(types.InlineKeyboardButton('На главную', callback_data='user'))
        markup.add(*buttons)

        bot.send_message(msg.chat.id, f'Вы выбрали лекцию {date}'
                                            f' по предмету: {subj}', reply_markup=markup)
        #bot.edit_message_text(chat_id=msg.chat.id, message_id=msg.id, text=f'Вы выбрали лекцию {date}'
        #                                    f' по предмету: {subj}', reply_markup=markup)

        
        return



    reply_content = smd

    for el in words[1:]:
        reply_content = reply_content[el]


    markup = types.InlineKeyboardMarkup()
    buttons = []
    buttons = [types.InlineKeyboardButton(obj, callback_data=call.data+'|'+obj) for obj in reply_content]

    if len(words) > 1:
        buttons.append(types.InlineKeyboardButton('Назад', callback_data='|'.join(words[:-1])))
    markup.add(*buttons)

    if len(words) == 1:
        print(msg.from_user.username)
        if msg.from_user.username in admins:
            markup.add(types.InlineKeyboardButton('Панель админа', callback_data='admin'))
        #bot.send_message(msg.chat.id, "Выберите предмет:", reply_markup=markup)
        bot.edit_message_text(chat_id=msg.chat.id, message_id=msg.id, text='Выберите предмет', reply_markup=markup)
    elif len(words) == 2:
        #bot.send_message(msg.chat.id, "Выберите месяц:", reply_markup=markup)
        bot.edit_message_text(chat_id=msg.chat.id, message_id=msg.id, text=f'Выберите месяц:', reply_markup=markup)
    elif len(words) == 3:
        #bot.send_message(msg.chat.id, "Выберите дату", reply_markup=markup)
        bot.edit_message_text(chat_id=msg.chat.id, message_id=msg.id, text='Выберите дату:', reply_markup=markup)
    return

try:
    bot.polling(none_stop=True, interval=1)
except Exception as e:
    extra_shutdown()