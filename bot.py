import telebot
from telebot import types
import psycopg2
import datetime

# Получить текущую дату
current_date = datetime.date.today()
# Получить день недели (0 - понедельник, 1 - вторник, и так далее)
current_day_of_week = current_date.weekday()
# Строковое представление дня недели
days_of_week = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
today = days_of_week[current_day_of_week]


# Подключение к базе данных PostgreSQL
db_params = {
    "dbname": "postgres",
    "user": "postgres",
    "password": "56121234",
    "host": "localhost",
    "port": "5432",
}
conn = psycopg2.connect(**db_params)
cursor = conn.cursor()

# Создание объекта бота
bot_token = "6731059032:AAHDW4X-kNB1hfTXv2h9hBc5EKV9p5WIimU"
bot = telebot.TeleBot(bot_token)

# Глобальные переменные для хранения выбора пользователя
subgroup = None  # Выбранная подгруппа
selected_day = None  # Выбранный день недели
# Создание состояний
user_states = {}

# Создание клавиатуры с кнопками для дней недели
keyboardDay = types.ReplyKeyboardMarkup(row_width=3)
Groop_botton = types.ReplyKeyboardMarkup(row_width=3)

firstPG_button = types.KeyboardButton("Первая подгруппа")
secondPG_button = types.KeyboardButton("Вторая подгруппа")

monday_button = types.KeyboardButton("Понедельник")
tuesday_button = types.KeyboardButton("Вторник")
wednesday_button = types.KeyboardButton("Среда")
thursday_button = types.KeyboardButton("Четверг")
friday_button = types.KeyboardButton("Пятница")
saturday_button = types.KeyboardButton("Суббота")
week_button = types.KeyboardButton("Расписание на текущую неделю")
week_sled_button = types.KeyboardButton("Расписание на следующую неделю")
mtuci_button = types.KeyboardButton("/mtuci")
 # Создаем клавиатуру с выбором подгруппы
keyboard = types.ReplyKeyboardMarkup(row_width=2)

Groop_botton.add(firstPG_button, secondPG_button)

keyboardDay.add(monday_button, tuesday_button, wednesday_button, thursday_button, friday_button, saturday_button)


@bot.message_handler(commands=['start'])
def handle_start(message):
    # Приветственное сообщение
    bot.send_message(message.chat.id, "Добро пожаловать! Я ваш бот с расписанием.")
    bot.send_message(message.chat.id, "Выберите подгруппу:", reply_markup=Groop_botton)

@bot.message_handler(commands=['help'])
def handle_help(message):
    # Информация о командах
    help_text = """
    Доступные команды:
    /today - Расписание на сегодня
    /tomorrow - Расписание на завтра
    /week - Текущая неделя
    /mtuci - Официальный сайт МТУСИ
    """
    bot.send_message(message.chat.id, help_text)

# Обработчик команды /today
@bot.message_handler(commands=['today'])
def handle_today(message):
    if subgroup:
        # Здесь вы можете извлекать и отправлять расписание на сегодня
        schedule = get_schedule(subgroup, today, message)
        if schedule:
            bot.send_message(message.chat.id, schedule)

    else:
         bot.send_message(message.chat.id, "Подгруппу выбери, дурачок")


@bot.message_handler(commands=['tomorrow'])
def handle_tomorrow(message):
    if subgroup:
        # Получаем сегодняшний день недели (0 - понедельник, 1 - вторник и так далее)
        current_day = datetime.date.today().weekday()
        # Вычисляем день недели для завтра
        tomorrow1 = ((current_day + 1) % 7)
        days_of_tomorrow = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
        tomorrow = days_of_tomorrow[tomorrow1]
        # Здесь вы можете извлекать и отправлять расписание на завтра
        schedule = get_schedule(subgroup, tomorrow, message)
        if schedule:
            bot.send_message(message.chat.id, schedule)
    else:
         bot.send_message(message.chat.id, "Пожалуйста, выберите подгруппу")

@bot.message_handler(commands=['week'])
def handle_week(message):
    if subgroup:
        current_week = get_current_week()
        # Определение текущей недели (верхняя/нижняя) и отправка пользователю
        if current_week % 2 == 1:
            bot.send_message(message.chat.id, "Текущая неделя: Знаменатель (чётная)")
        else:
            bot.send_message(message.chat.id, "Текущая неделя: Числитель (нечётная)")


@bot.message_handler(commands=['mtuci'])
def handle_mtuci(message):
    # Отправка ссылки на официальный сайт МТУСИ
    bot.send_message(message.chat.id, "Официальный сайт МТУСИ: https://mtuci.ru/")

@bot.message_handler(func=lambda message: True, content_types=["text"])
def handle_message(message):
    if message.text == "Первая подгруппа" or message.text == "Вторая подгруппа":
        # Обработка выбора подгруппы
        global subgroup
        if message.text == "Первая подгруппа":
            subgroup = 1
        else:
            subgroup = 2

        bot.send_message(message.chat.id, f"Вы выбрали {message.text}. Теперь выберите день недели:", reply_markup=keyboardDay)
    elif message.text in ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"]:
        # Обработка выбора дня недели
        selected_day = message.text
        schedule = get_schedule(subgroup, selected_day, message)
        if schedule:
            bot.send_message(message.chat.id, schedule)



@bot.message_handler(func=lambda message: True, content_types=["text"])
def get_schedule(subgroup, day, message):
    if not day == 'Воскресенье':

        subgroup = str(subgroup)
        chsznam = str(get_current_week())

        # Подключение к базе данных
        conn = psycopg2.connect(**db_params)
        cursor = conn.cursor()

        # SQL-запрос для получения расписания
        query = """
            SELECT subject.name, timetable.time, teacher.full_name
            FROM timetable
            INNER JOIN subject ON timetable.subject_id = subject.id
            INNER JOIN teacher ON subject.id = teacher.subject_id
            WHERE timetable.podGroop = %s AND timetable.chsznam = %s AND timetable.day = %s
            ORDER BY timetable.time;  -- Сортировка по времени
        """

        # Выполнение SQL-запроса с параметрами
        cursor.execute(query, (subgroup, chsznam, day))

        # Получение результатов запроса
        schedule_data = cursor.fetchall()

        # Закрытие соединения с базой данных
        conn.close()

        formatted_schedule = ""
        if schedule_data:
            formatted_schedule += f"{day}\n{'-' * 101}\n"  # День недели и разделительная линия
            current_time = None  # Инициализируем текущее время
            for row in schedule_data:
                subject, time, teacher = row
                if time != current_time:  # Если время изменилось, добавляем новую строку времени
                    formatted_schedule += f"Время: {time}\n"
                    current_time = time
                formatted_schedule += f"{subject}\n"
                formatted_schedule += f"Преподаватель: {teacher}\n"
                formatted_schedule += f"{'-' * 101}\n"
        else:
            formatted_schedule = "Расписание не найдено."

        if formatted_schedule:
            bot.send_message(message.chat.id, formatted_schedule)  # Отправляем расписание
        else:
            bot.send_message(message.chat.id, "Расписание не найдено.")
    else:
        bot.send_message(message.chat.id, "Сегодня выходной, дурачок")




def get_current_week():
    today = datetime.date.today()
    # Дата начала учебного года (первого сентября)
    start_of_academic_year = datetime.date(today.year, 9, 1)

    # Разница в днях между текущей датой и началом учебного года
    days_diff = (today - start_of_academic_year).days

    # Разница в неделях (7 дней в неделе)
    weeks_diff = days_diff // 7

    if weeks_diff % 2 == 0:
        return 1
    else:
        return 2

# Запуск бота
if __name__ == "__main__":
    bot.polling()

# Закрытие соединения с базой данных при выходе
conn.close()
