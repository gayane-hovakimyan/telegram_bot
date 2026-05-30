from aiogram import Router

from . import create_cv, fallback, my_cv, settings, start


def build_router() -> Router:
    root = Router()
    # State-bound flows first, fallback last.
    root.include_router(start.router)
    root.include_router(create_cv.router)
    root.include_router(my_cv.router)
    root.include_router(settings.router)
    root.include_router(fallback.router)
    return root
