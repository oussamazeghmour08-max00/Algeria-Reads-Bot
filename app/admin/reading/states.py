from aiogram.fsm.state import State, StatesGroup


class EditReadingState(StatesGroup):
    value = State()


class EditResourcesState(StatesGroup):
    value = State()


class AgendaImportState(StatesGroup):
    waiting_csv = State()
