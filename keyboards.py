from aiogram import types

def main_keyboard():
    keyboard = [
        [types.KeyboardButton(text="📊 Анализ финансов"), types.KeyboardButton(text="📱 Пост для соцсетей")],
        [types.KeyboardButton(text="📝 Договор оказания услуг"), types.KeyboardButton(text="⚖️ Юридический вопрос")],  # Изменено здесь
        [types.KeyboardButton(text="💡 Идеи для бизнеса")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def exit_keyboard():
    keyboard = [[types.KeyboardButton(text="🚪 Выйти в главное меню")]]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def period_keyboard():
    keyboard = [
        [types.KeyboardButton(text="неделя"), types.KeyboardButton(text="месяц")],
        [types.KeyboardButton(text="3 месяца"), types.KeyboardButton(text="пол года")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def social_platforms_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Телеграм"), types.KeyboardButton(text="Инстаграм")],
        [types.KeyboardButton(text="ВКонтакте"), types.KeyboardButton(text="Без формата")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def legal_categories_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Регистрация бизнеса")],
        [types.KeyboardButton(text="Налоги и отчетность")],
        [types.KeyboardButton(text="Договоры и сделки")],
        [types.KeyboardButton(text="Трудовые отношения")],
        [types.KeyboardButton(text="Споры и претензии")],
        [types.KeyboardButton(text="Проверки")],
        [types.KeyboardButton(text="Интеллектуальная собственность")],
        [types.KeyboardButton(text="Другое")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# КЛАВИАТУРЫ ДЛЯ СОЦСЕТЕЙ

def social_goal_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Продажа товара/услуги")],
        [types.KeyboardButton(text="Привлечение подписчиков")],
        [types.KeyboardButton(text="Узнаваемость бренда")],
        [types.KeyboardButton(text="Вовлечение")],
        [types.KeyboardButton(text="Информирование о новости/акции")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def cta_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Перейдите по ссылке в профиль")],
        [types.KeyboardButton(text="Закажите сейчас / Узнайте цену")],
        [types.KeyboardButton(text="Напишите 'Хочу' в комментарии")],
        [types.KeyboardButton(text="Ответьте на вопрос ниже")],
        [types.KeyboardButton(text="Сохраните пост, чтобы не потерять")],
        [types.KeyboardButton(text="Другой")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def tone_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Деловой и экспертный")],
        [types.KeyboardButton(text="Дружеский и неформальный")],
        [types.KeyboardButton(text="Вдохновляющий и мотивирующий")],
        [types.KeyboardButton(text="Юмористический и легкий")],
        [types.KeyboardButton(text="Срочный и новостной")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# КЛАВИАТУРЫ ДЛЯ РЕГЕСТРАЦИИ
def business_type_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Услуги")],
        [types.KeyboardButton(text="Розничная торговля")],
        [types.KeyboardButton(text="Производство")],
        [types.KeyboardButton(text="Интернет-бизнес")],
        [types.KeyboardButton(text="Общественное питание")],
        [types.KeyboardButton(text="Другое")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def employee_count_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Только я")],
        [types.KeyboardButton(text="2-5 человек")],
        [types.KeyboardButton(text="6-15 человек")],
        [types.KeyboardButton(text="16-50 человек")],
        [types.KeyboardButton(text="Более 50 человек")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def business_stage_keyboard():
    keyboard = [
        [types.KeyboardButton(text="Запуск (до 3 месяцев)")],
        [types.KeyboardButton(text="Рост (3-12 месяцев)")],
        [types.KeyboardButton(text="Стабильность (1-3 года)")],
        [types.KeyboardButton(text="Расширение (более 3 лет)")],
        [types.KeyboardButton(text="🚪 Выйти в главное меню")]
    ]
    return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

