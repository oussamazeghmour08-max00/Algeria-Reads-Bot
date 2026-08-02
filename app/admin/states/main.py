from aiogram.fsm.state import State, StatesGroup


class SettingEditState(StatesGroup):
    waiting_value = State()


class AdminAddState(StatesGroup):
    waiting_telegram_id = State()
    waiting_full_name = State()
    waiting_role = State()
