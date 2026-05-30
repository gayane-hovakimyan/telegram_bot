"""i18n strings for the CV bot.

Languages: en (English), ru (Russian), hy (Armenian).
Look-up: t(key, lang) -> translated string, falling back to English.
"""

LANGS = ["en", "ru", "hy"]

LANG_NAMES = {
    "en": "🇬🇧 English",
    "ru": "🇷🇺 Русский",
    "hy": "🇦🇲 Հայերեն",
}

STRINGS: dict[str, dict[str, str]] = {
    # ---------------------------------------------------------------- generic
    "choose_language": {
        "en": "🌐 Choose your language / Выберите язык / Ընտրեք լեզուն",
        "ru": "🌐 Choose your language / Выберите язык / Ընտրեք լեզուն",
        "hy": "🌐 Choose your language / Выберите язык / Ընտրեք լեզուն",
    },
    "welcome_intro": {
        "en": (
            "👋 Hi! I'll help you build a professional CV step by step.\n\n"
            "I'll ask you a series of questions, then send back a polished PDF.\n\n"
            "Tips:\n"
            "• /skip — leave an optional field blank\n"
            "• /cancel — stop the current flow and go back to the menu"
        ),
        "ru": (
            "👋 Привет! Я помогу составить профессиональное резюме шаг за шагом.\n\n"
            "Я задам несколько вопросов и пришлю готовый PDF.\n\n"
            "Подсказки:\n"
            "• /skip — пропустить необязательное поле\n"
            "• /cancel — выйти из шага и вернуться в меню"
        ),
        "hy": (
            "👋 Բարև: Ես կօգնեմ կազմել պրոֆեսիոնալ ինքնակենսագրական քայլ առ քայլ։\n\n"
            "Ես կտամ մի շարք հարցեր և կուղարկեմ պատրաստ PDF։\n\n"
            "Հուշումներ՝\n"
            "• /skip — բաց թողնել ոչ պարտադիր դաշտը\n"
            "• /cancel — դուրս գալ քայլից և վերադառնալ մենյու"
        ),
    },
    "use_menu": {
        "en": "Please use the menu below or /start.",
        "ru": "Используйте меню ниже или /start.",
        "hy": "Օգտագործեք ներքևի մենյուն կամ /start։",
    },
    "cancelled": {
        "en": "❌ Cancelled.",
        "ru": "❌ Отменено.",
        "hy": "❌ Չեղարկվեց։",
    },
    "no_cv_yet": {
        "en": "You haven't created a CV yet. Tap “Create CV” to start.",
        "ru": "Вы ещё не создали резюме. Нажмите «Создать резюме», чтобы начать.",
        "hy": "Դուք դեռ չեք ստեղծել ինքնակենսագրական։ Սեղմեք «Ստեղծել CV»՝ սկսելու համար։",
    },
    "pdf_ready": {
        "en": "✅ Here is your CV!",
        "ru": "✅ Ваше резюме готово!",
        "hy": "✅ Ձեր CV-ն պատրաստ է!",
    },
    "cv_deleted": {
        "en": "🗑 Your CV data has been deleted.",
        "ru": "🗑 Данные вашего резюме удалены.",
        "hy": "🗑 Ձեր CV տվյալները ջնջվել են։",
    },
    "validation_email": {
        "en": "That doesn't look like a valid email. Please try again, or send /skip.",
        "ru": "Это не похоже на корректный email. Попробуйте ещё раз или /skip.",
        "hy": "Սա վավեր email-ի նման չէ։ Փորձեք կրկին կամ ուղարկեք /skip։",
    },
    "lang_changed": {
        "en": "🌐 Language updated.",
        "ru": "🌐 Язык обновлён.",
        "hy": "🌐 Լեզուն թարմացվեց։",
    },
    "back_to_menu": {
        "en": "« Back to menu",
        "ru": "« Назад в меню",
        "hy": "« Վերադառնալ մենյու",
    },
    "help_text": {
        "en": (
            "ℹ️ How it works:\n"
            "1. Tap “Create CV” and answer the questions.\n"
            "2. Add as many work and education entries as you need.\n"
            "3. Get your PDF back.\n\n"
            "Commands: /start, /menu, /cancel, /skip"
        ),
        "ru": (
            "ℹ️ Как это работает:\n"
            "1. Нажмите «Создать резюме» и ответьте на вопросы.\n"
            "2. Добавьте сколько нужно мест работы и учёбы.\n"
            "3. Получите готовый PDF.\n\n"
            "Команды: /start, /menu, /cancel, /skip"
        ),
        "hy": (
            "ℹ️ Ինչպես է աշխատում՝\n"
            "1. Սեղմեք «Ստեղծել CV» և պատասխանեք հարցերին։\n"
            "2. Ավելացրեք այնքան աշխատանք և կրթություն, որքան անհրաժեշտ է։\n"
            "3. Ստացեք պատրաստ PDF։\n\n"
            "Հրամաններ՝ /start, /menu, /cancel, /skip"
        ),
    },

    # ------------------------------------------------------------------ menu
    "menu_create_cv": {"en": "📝 Create / Update CV", "ru": "📝 Создать / Обновить резюме", "hy": "📝 Ստեղծել / Թարմացնել CV"},
    "menu_my_cv": {"en": "📄 My CV", "ru": "📄 Моё резюме", "hy": "📄 Իմ CV-ն"},
    "menu_language": {"en": "🌐 Language", "ru": "🌐 Язык", "hy": "🌐 Լեզու"},
    "menu_help": {"en": "ℹ️ Help", "ru": "ℹ️ Помощь", "hy": "ℹ️ Օգնություն"},
    "menu_prompt": {
        "en": "What would you like to do?",
        "ru": "Что хотите сделать?",
        "hy": "Ի՞նչ կցանկանայիք անել։",
    },

    # ---------------------------------------------------------- question prompts
    "ask_full_name": {
        "en": "👤 What's your full name?",
        "ru": "👤 Как ваше полное имя?",
        "hy": "👤 Ո՞րն է ձեր լրիվ անունը։",
    },
    "ask_email": {
        "en": "✉️ Your email address?",
        "ru": "✉️ Ваш email?",
        "hy": "✉️ Ձեր email-ը։",
    },
    "ask_location": {
        "en": "📍 Your location (city, country)?",
        "ru": "📍 Ваше местоположение (город, страна)?",
        "hy": "📍 Ձեր գտնվելու վայրը (քաղաք, երկիր)։",
    },
    "ask_linkedin": {
        "en": "🔗 LinkedIn URL (or /skip):",
        "ru": "🔗 Ссылка на LinkedIn (или /skip):",
        "hy": "🔗 LinkedIn հղում (կամ /skip)։",
    },
    "ask_github": {
        "en": "🐙 GitHub URL (or /skip):",
        "ru": "🐙 Ссылка на GitHub (или /skip):",
        "hy": "🐙 GitHub հղում (կամ /skip)։",
    },
    "ask_technical_skills": {
        "en": "💻 List your technical skills (comma-separated):",
        "ru": "💻 Перечислите технические навыки (через запятую):",
        "hy": "💻 Թվարկեք ձեր տեխնիկական հմտությունները (բաժանված ստորակետով)։",
    },
    "ask_soft_skills": {
        "en": "🤝 List your soft skills (comma-separated):",
        "ru": "🤝 Перечислите soft skills (через запятую):",
        "hy": "🤝 Թվարկեք ձեր soft skills-ը (բաժանված ստորակետով)։",
    },
    "ask_spoken_languages": {
        "en": "🗣 What languages do you speak? E.g. “English (C1), Russian (native)”:",
        "ru": "🗣 На каких языках вы говорите? Напр. «English (C1), Russian (native)»:",
        "hy": "🗣 Ի՞նչ լեզուներով եք խոսում։ Օր.՝ «English (C1), Armenian (native)»։",
    },
    "ask_job_title": {
        "en": "💼 Your job title / professional headline (or /skip):",
        "ru": "💼 Ваша должность / профессиональный заголовок (или /skip):",
        "hy": "💼 Ձեր պաշտոնը / մասնագիտական վերնագիր (կամ /skip)։",
    },
    "ask_phone": {
        "en": "📞 Your phone number (or /skip):",
        "ru": "📞 Ваш номер телефона (или /skip):",
        "hy": "📞 Ձեր հեռախոսահամարը (կամ /skip)։",
    },
    "ask_photo": {
        "en": "📷 Send a photo for your CV, or /skip:",
        "ru": "📷 Отправьте фото для резюме или /skip:",
        "hy": "📷 Ուղարկեք լուսանկար CV-ի համար կամ /skip։",
    },
    "photo_received": {
        "en": "✅ Photo saved.",
        "ru": "✅ Фото сохранено.",
        "hy": "✅ Լուսանկարը պահպանվեց։",
    },
    "photo_invalid": {
        "en": "That doesn't look like a photo. Send an image, or /skip.",
        "ru": "Это не похоже на фото. Отправьте изображение или /skip.",
        "hy": "Սա լուսանկար չէ։ Ուղարկեք պատկեր կամ /skip։",
    },
    "ask_profile_summary": {
        "en": "📝 A short profile summary about you (1–3 sentences), or /skip:",
        "ru": "📝 Короткое резюме о вас (1–3 предложения) или /skip:",
        "hy": "📝 Կարճ ինքնակենսագրական ձեր մասին (1–3 նախադասություն) կամ /skip։",
    },
    "ask_dob": {
        "en": "🎂 Date of birth (e.g. “15 May 1995”), or /skip:",
        "ru": "🎂 Дата рождения (напр. «15 мая 1995»), или /skip:",
        "hy": "🎂 Ծննդյան ամսաթիվ (օր.՝ «15 մայիս 1995»), կամ /skip։",
    },
    "ask_place_of_birth": {
        "en": "📍 Place of birth, or /skip:",
        "ru": "📍 Место рождения или /skip:",
        "hy": "📍 Ծննդյան վայր կամ /skip։",
    },
    "ask_nationality": {
        "en": "🌐 Nationality, or /skip:",
        "ru": "🌐 Гражданство или /skip:",
        "hy": "🌐 Քաղաքացիություն կամ /skip։",
    },
    "ask_language_name": {
        "en": "🗣 Language name (e.g. “English”):",
        "ru": "🗣 Название языка (напр. «English»):",
        "hy": "🗣 Լեզվի անվանումը (օր.՝ «English»)։",
    },
    "ask_language_level": {
        "en": "Pick proficiency for {name}:",
        "ru": "Выберите уровень для {name}:",
        "hy": "Ընտրեք մակարդակ {name}-ի համար՝",
    },
    "ask_language_more": {
        "en": "Add another language?",
        "ru": "Добавить ещё один язык?",
        "hy": "Ավելացնե՞լ ևս մեկ լեզու։",
    },
    "ask_work_position": {
        "en": "💼 Work entry — position / job title:",
        "ru": "💼 Запись об опыте — должность:",
        "hy": "💼 Աշխատանքային գրառում՝ պաշտոն։",
    },
    "ask_work_company": {
        "en": "🏢 Company name:",
        "ru": "🏢 Название компании:",
        "hy": "🏢 Ընկերության անվանումը։",
    },
    "ask_work_period": {
        "en": "📅 Period (e.g. “Jan 2022 — Present”):",
        "ru": "📅 Период (напр. «янв 2022 — настоящее время»):",
        "hy": "📅 Ժամանակահատված (օր.՝ «հնվ 2022 — ներկայումս»)։",
    },
    "ask_work_description": {
        "en": "✏️ Short description of your responsibilities and achievements (or /skip):",
        "ru": "✏️ Короткое описание обязанностей и достижений (или /skip):",
        "hy": "✏️ Կարճ նկարագրություն պարտականությունների և ձեռքբերումների մասին (կամ /skip)։",
    },
    "ask_work_more": {
        "en": "Add another work entry?",
        "ru": "Добавить ещё одно место работы?",
        "hy": "Ավելացնե՞լ ևս մեկ աշխատանք։",
    },
    "ask_edu_institution": {
        "en": "🎓 Education — institution / school name:",
        "ru": "🎓 Образование — учебное заведение:",
        "hy": "🎓 Կրթություն՝ ուսումնական հաստատության անվանումը։",
    },
    "ask_edu_degree": {
        "en": "📜 Degree / programme:",
        "ru": "📜 Степень / специальность:",
        "hy": "📜 Աստիճան / մասնագիտություն։",
    },
    "ask_edu_period": {
        "en": "📅 Period (e.g. “2018 — 2022”):",
        "ru": "📅 Период (напр. «2018 — 2022»):",
        "hy": "📅 Ժամանակահատված (օր.՝ «2018 — 2022»)։",
    },
    "ask_edu_more": {
        "en": "Add another education entry?",
        "ru": "Добавить ещё одно образование?",
        "hy": "Ավելացնե՞լ ևս մեկ կրթություն։",
    },

    # -------------------------------------------------------------- buttons
    "btn_add_another": {"en": "➕ Add another", "ru": "➕ Добавить ещё", "hy": "➕ Ավելացնել ևս մեկ"},
    "btn_done": {"en": "✅ Done", "ru": "✅ Готово", "hy": "✅ Պատրաստ է"},
    "btn_skip": {"en": "⏭ Skip", "ru": "⏭ Пропустить", "hy": "⏭ Բաց թողնել"},
    "btn_yes": {"en": "Yes", "ru": "Да", "hy": "Այո"},
    "btn_no": {"en": "No", "ru": "Нет", "hy": "Ոչ"},
    "btn_regenerate": {"en": "🔄 Regenerate PDF", "ru": "🔄 Сгенерировать заново", "hy": "🔄 Կրկին գեներացնել"},
    "btn_edit": {"en": "✏️ Edit", "ru": "✏️ Редактировать", "hy": "✏️ Խմբագրել"},
    "btn_delete": {"en": "🗑 Delete", "ru": "🗑 Удалить", "hy": "🗑 Ջնջել"},
    "btn_confirm_delete": {
        "en": "Yes, delete everything",
        "ru": "Да, удалить всё",
        "hy": "Այո, ջնջել ամեն ինչ",
    },
    "confirm_delete_q": {
        "en": "⚠️ This will erase all your CV data. Are you sure?",
        "ru": "⚠️ Это сотрёт все данные резюме. Уверены?",
        "hy": "⚠️ Սա կջնջի ձեր ամբողջ CV տվյալները։ Համոզվա՞ծ եք։",
    },

    # ------------------------------------------------------------ my_cv view
    "my_cv_title": {
        "en": "📄 Your CV so far:",
        "ru": "📄 Ваше резюме на данный момент:",
        "hy": "📄 Ձեր CV-ն մինչ այժմ՝",
    },
    "field_name": {"en": "Name", "ru": "Имя", "hy": "Անուն"},
    "field_email": {"en": "Email", "ru": "Email", "hy": "Email"},
    "field_location": {"en": "Location", "ru": "Местоположение", "hy": "Գտնվելու վայր"},
    "field_linkedin": {"en": "LinkedIn", "ru": "LinkedIn", "hy": "LinkedIn"},
    "field_github": {"en": "GitHub", "ru": "GitHub", "hy": "GitHub"},
    "field_tech_skills": {"en": "Technical skills", "ru": "Технические навыки", "hy": "Տեխնիկական հմտություններ"},
    "field_soft_skills": {"en": "Soft skills", "ru": "Soft skills", "hy": "Soft skills"},
    "field_languages": {"en": "Languages", "ru": "Языки", "hy": "Լեզուներ"},
    "field_work": {"en": "Work experience", "ru": "Опыт работы", "hy": "Աշխատանքային փորձ"},
    "field_education": {"en": "Education", "ru": "Образование", "hy": "Կրթություն"},
    "field_empty": {"en": "(empty)", "ru": "(пусто)", "hy": "(դատարկ)"},
    "field_job_title": {"en": "Job title", "ru": "Должность", "hy": "Պաշտոն"},
    "field_phone": {"en": "Phone", "ru": "Телефон", "hy": "Հեռախոս"},
    "field_photo": {"en": "Photo", "ru": "Фото", "hy": "Լուսանկար"},
    "field_photo_attached": {"en": "attached", "ru": "прикреплено", "hy": "կցված է"},
    "field_profile": {"en": "Profile", "ru": "О себе", "hy": "Մասին"},
    "field_dob": {"en": "Date of birth", "ru": "Дата рождения", "hy": "Ծննդյան ամսաթիվ"},
    "field_pob": {"en": "Place of birth", "ru": "Место рождения", "hy": "Ծննդյան վայր"},
    "field_nationality": {"en": "Nationality", "ru": "Гражданство", "hy": "Քաղաքացիություն"},
    "field_template": {"en": "Template", "ru": "Шаблон", "hy": "Ձևանմուշ"},

    # ---------------------------------------------------------- template picker
    "pick_template": {
        "en": "🧩 Pick a CV template:",
        "ru": "🧩 Выберите шаблон резюме:",
        "hy": "🧩 Ընտրեք CV-ի ձևանմուշը՝",
    },
    "change_template_prompt": {
        "en": "🧩 Pick a new template:",
        "ru": "🧩 Выберите новый шаблон:",
        "hy": "🧩 Ընտրեք նոր ձևանմուշ՝",
    },
    "template_changed": {
        "en": "🧩 Template updated.",
        "ru": "🧩 Шаблон обновлён.",
        "hy": "🧩 Ձևանմուշը թարմացվեց։",
    },
    "btn_change_template": {
        "en": "🧩 Change template",
        "ru": "🧩 Сменить шаблон",
        "hy": "🧩 Փոխել ձևանմուշը",
    },
    "template_minimal": {
        "en": "Minimal sidebar",
        "ru": "Минималистичный",
        "hy": "Մինիմալ",
    },
    "template_detailed": {
        "en": "Detailed (photo + extras)",
        "ru": "Детальный (фото + блоки)",
        "hy": "Մանրամասն (լուսանկար + բլոկներ)",
    },

    # ----------------------------------------------------------- palette picker
    "pick_palette": {
        "en": "🎨 Almost done! Pick a colour palette for your CV:",
        "ru": "🎨 Почти готово! Выберите цветовую палитру для резюме:",
        "hy": "🎨 Գրեթե պատրաստ է։ Ընտրեք CV-ի գունային գունապնակ՝",
    },
    "change_palette_prompt": {
        "en": "🎨 Pick a new colour palette:",
        "ru": "🎨 Выберите новую цветовую палитру:",
        "hy": "🎨 Ընտրեք նոր գունային գունապնակ՝",
    },
    "palette_changed": {
        "en": "🎨 Palette updated.",
        "ru": "🎨 Палитра обновлена.",
        "hy": "🎨 Գունապնակը թարմացվեց։",
    },
    "btn_change_palette": {
        "en": "🎨 Change palette",
        "ru": "🎨 Сменить палитру",
        "hy": "🎨 Փոխել գունապնակը",
    },
    "palette_navy": {"en": "🟦 Navy", "ru": "🟦 Тёмно-синий", "hy": "🟦 Մուգ կապույտ"},
    "palette_burgundy": {"en": "🟥 Burgundy", "ru": "🟥 Бордовый", "hy": "🟥 Բորդո"},
    "palette_forest": {"en": "🟩 Forest", "ru": "🟩 Лесной зелёный", "hy": "🟩 Անտառային կանաչ"},
    "palette_charcoal": {"en": "⬛️ Charcoal", "ru": "⬛️ Угольный", "hy": "⬛️ Ածխագույն"},

    # -------------------------------------------------------------- PDF headings
    "pdf_heading_tech_skills": {"en": "Technical Skills", "ru": "Технические навыки", "hy": "Տեխնիկական հմտություններ"},
    "pdf_heading_soft_skills": {"en": "Soft Skills", "ru": "Soft Skills", "hy": "Soft Skills"},
    "pdf_heading_languages": {"en": "Languages", "ru": "Языки", "hy": "Լեզուներ"},
    "pdf_heading_work": {"en": "Work Experience", "ru": "Опыт работы", "hy": "Աշխատանքային փորձ"},
    "pdf_heading_education": {"en": "Education", "ru": "Образование", "hy": "Կրթություն"},
    # Detailed-template specific sidebar headings
    "pdf_heading_contact": {"en": "Contact", "ru": "Контакты", "hy": "Կապ"},
    "pdf_heading_links": {"en": "Links", "ru": "Ссылки", "hy": "Հղումներ"},
    "pdf_heading_personal_info": {"en": "Personal Info", "ru": "Личная информация", "hy": "Անձնական տվյալներ"},
    "pdf_heading_profile": {"en": "Profile", "ru": "О себе", "hy": "Մասին"},
    # Date-of-birth / place / nationality sidebar labels
    "pdf_label_dob": {"en": "Date of Birth", "ru": "Дата рождения", "hy": "Ծննդյան ամսաթիվ"},
    "pdf_label_pob": {"en": "Place of Birth", "ru": "Место рождения", "hy": "Ծննդյան վայր"},
    "pdf_label_nationality": {"en": "Nationality", "ru": "Гражданство", "hy": "Քաղաքացիություն"},
}


def t(key: str, lang: str = "en", **fmt) -> str:
    """Look up a translation. Falls back to English. Substitutes {placeholders}."""
    bundle = STRINGS.get(key, {})
    s = bundle.get(lang) or bundle.get("en") or key
    if fmt:
        try:
            s = s.format(**fmt)
        except (KeyError, IndexError):
            pass
    return s
