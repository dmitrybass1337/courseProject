"""
utils/logger.py — Модуль структурированного логирования для DevAssistant.

Все ключевые действия агента (план, генерация кода, исполнение, ошибки)
записываются в файл agent.log и дублируются в консоль.
Это обеспечивает полный аудит работы системы (требование Блока 4).
"""

import logging
import os

LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "agent.log")


def setup_logger(name: str = "DevAssistant", level: int = logging.DEBUG) -> logging.Logger:
    """
    Создаёт и возвращает настроенный логгер.

    - Файловый хендлер (agent.log) — полная запись всех событий.
    - Консольный хендлер — краткий вывод для разработчика.
    """
    logger = logging.getLogger(name)

    # Предотвращаем дублирование хендлеров при повторном вызове
    if logger.handlers:
        return logger

    logger.setLevel(level)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # --- Файловый хендлер (подробный лог) ---
    fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    # --- Консольный хендлер (краткий вывод) ---
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    return logger


# Глобальный экземпляр логгера для импорта в другие модули
logger = setup_logger()
