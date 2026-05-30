from aiogram.fsm.state import State, StatesGroup


class Onboarding(StatesGroup):
    lang = State()


class CreateCV(StatesGroup):
    # Personal info
    full_name = State()
    job_title = State()
    email = State()
    phone = State()
    location = State()
    linkedin = State()
    github = State()

    # Optional photo + bio
    photo = State()
    profile_summary = State()

    # Personal info (used by the detailed template only)
    dob = State()
    place_of_birth = State()
    nationality = State()

    # Skills
    technical_skills = State()
    soft_skills = State()

    # Spoken languages loop — structured (name + level)
    language_name = State()
    language_level = State()
    language_more = State()

    # Work experience loop
    work_position = State()
    work_company = State()
    work_period = State()
    work_description = State()
    work_more = State()

    # Education loop
    edu_institution = State()
    edu_degree = State()
    edu_period = State()
    edu_more = State()

    # Final: pick template, then palette
    template = State()
    palette = State()


class Settings(StatesGroup):
    changing_lang = State()


class Delete(StatesGroup):
    confirming = State()
