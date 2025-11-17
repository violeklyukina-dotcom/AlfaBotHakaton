from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from database import db
from llm import llm
from states import UserStates
from keyboards import main_keyboard, exit_keyboard, period_keyboard

finance_router = Router()


@finance_router.message(F.text == "📊 Анализ финансов")
async def financial_analysis_start(message: types.Message, state: FSMContext):
    """Начало финансового анализа"""
    await message.answer(
        "💸 Давайте проанализируем основные финансовые показатели\n\n"
        "Какой период вы хотите проанализировать?",
        reply_markup=period_keyboard()
    )
    await state.set_state(UserStates.waiting_financial_period)


@finance_router.message(UserStates.waiting_financial_period)
async def process_financial_period(message: types.Message, state: FSMContext):
    """Обработка выбора периода"""
    if message.text not in ["неделя", "месяц", "3 месяца", "пол года"]:
        await message.answer("Пожалуйста, выберите период из предложенных вариантов:", reply_markup=period_keyboard())
        return

    await state.update_data(period=message.text)
    await message.answer(
        f"📈 Какова ваша общая выручка (доход) за {message.text}?",
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_financial_revenue)


@finance_router.message(UserStates.waiting_financial_revenue)
async def process_financial_revenue(message: types.Message, state: FSMContext):
    """Обработка выручки"""
    await state.update_data(revenue=message.text)
    await message.answer(
        "💰 Каковы ваши основные прямые расходы (себестоимость)?\n\n"
        "💡 Подсказка: Это затраты на сырье, товары для перепродажи, стоимость услуг подрядчиков?",
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_financial_direct_costs)


@finance_router.message(UserStates.waiting_financial_direct_costs)
async def process_financial_direct_costs(message: types.Message, state: FSMContext):
    """Обработка прямых расходов"""
    await state.update_data(direct_costs=message.text)

    data = await state.get_data()
    period = data.get('period', 'период')

    await message.answer(
        f"📊 Перечислите ваши основные операционные расходы за {period}:\n\n"
        "💡 Пример: Аренда, Зарплата, Маркетинг, Налоги, Коммунальные услуги",
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_financial_operational_costs)


@finance_router.message(UserStates.waiting_financial_operational_costs)
async def process_financial_operational_costs(message: types.Message, state: FSMContext):
    """Обработка операционных расходов"""
    await state.update_data(operational_costs=message.text)

    data = await state.get_data()
    period = data.get('period', 'период')

    await message.answer(
        f"💵 Сколько денег у вас на счетах и в кассе на начало и конец {period}?\n\n"
        "💡 Формат: 'На начало: X руб, на конец: Y руб'",
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_financial_cash_balance)


@finance_router.message(UserStates.waiting_financial_cash_balance)
async def process_financial_cash_balance(message: types.Message, state: FSMContext):
    """Обработка информации о денежных средствах"""
    await state.update_data(cash_balance=message.text)

    await message.answer(
        "🔄 Были ли в этом периоде крупные разовые доходы или расходы?\n\n"
        "💡 Пример: покупка оборудования, возврат кредита, получение инвестиций",
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_financial_one_time_operations)


@finance_router.message(UserStates.waiting_financial_one_time_operations)
async def process_financial_one_time_operations(message: types.Message, state: FSMContext):
    """Обработка разовых операций"""
    await state.update_data(one_time_operations=message.text)

    await message.answer(
        "📋 Как обстоят дела с дебиторской и кредиторской задолженностью?\n\n"
        "💡 Пример: 'Мне должны 50к, я должен 30к'",
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_financial_debt_info)


@finance_router.message(UserStates.waiting_financial_debt_info)
async def process_financial_debt_info(message: types.Message, state: FSMContext):
    """Обработка информации о задолженностях и генерация анализа"""
    await state.update_data(debt_info=message.text)

    data = await state.get_data()
    business_info = db.get_user_business(message.from_user.id)

    await message.answer("🔄 Анализирую финансовые данные...")

    response = await llm.generate_detailed_financial_analysis(data, business_info)
    db.save_conversation(message.from_user.id, f"Финансовый анализ: {data}", response)

    await message.answer(f"📊 **Финансовый анализ:**\n\n{response}", reply_markup=main_keyboard())
    await state.clear()

