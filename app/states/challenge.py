from aiogram.fsm.state import State, StatesGroup


class CreateChallengeState(StatesGroup):
    title = State()
    description = State()
    start_date = State()
    end_date = State()
    daily_xp = State()


class EditChallengeState(StatesGroup):
    value = State()