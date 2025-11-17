from aiogram.fsm.state import State, StatesGroup


class UserStates(StatesGroup):
    # Состояния для регистрации
    waiting_user_name = State()
    waiting_business_description = State()
    waiting_business_type = State()
    waiting_employee_count = State()
    waiting_business_stage = State()
    waiting_target_audience = State()

    # Состояния для финансового анализа
    waiting_financial_period = State()
    waiting_financial_revenue = State()
    waiting_financial_direct_costs = State()
    waiting_financial_operational_costs = State()
    waiting_financial_cash_balance = State()
    waiting_financial_one_time_operations = State()
    waiting_financial_debt_info = State()

    # Состояния для соцсетей
    waiting_social_platform = State()
    waiting_social_goal = State()
    waiting_social_cta = State()
    waiting_social_message = State()
    waiting_social_tone = State()
    waiting_social_details = State()

    # Состояния для юридической помощи
    waiting_legal_category = State()
    waiting_legal_question_detailed = State()

