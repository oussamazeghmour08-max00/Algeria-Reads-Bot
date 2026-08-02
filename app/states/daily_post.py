from aiogram.fsm.state import State, StatesGroup


class CreateDailyPostState(StatesGroup):
    title = State()
    content = State()
    pages_from = State()
    pages_to = State()
    discussion_question = State()
    xp_reward = State()
    image = State()
    resources = State()
    preview = State()