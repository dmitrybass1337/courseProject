"""
agent/tools/file_tools.py — Инструменты для работы с файловой системой.

WriteFile и ReadFile ограничены директорией workspace/ для безопасности.
Любая попытка выхода за пределы (path traversal) блокируется.
"""

import os
import json
from langchain.tools import tool
from utils.logger import logger

# Абсолютный путь к workspace (создаётся автоматически)
WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workspace")


def _ensure_workspace():
    """Создаёт директорию workspace/, если она не существует."""
    if not os.path.exists(WORKSPACE_DIR):
        os.makedirs(WORKSPACE_DIR, exist_ok=True)
        logger.info(f"FileTools: создана директория workspace/ в {WORKSPACE_DIR}")


def _safe_path(filename: str) -> str:
    """
    Возвращает безопасный абсолютный путь внутри workspace/.
    Блокирует path-traversal атаки (../../etc/passwd и т.п.).
    """
    # Убираем любые попытки навигации вверх
    clean_name = os.path.basename(filename)
    if clean_name != filename:
        # Если в имени файла есть разделители путей — это подозрительно,
        # но мы разрешаем подпапки (только внутри workspace)
        full_path = os.path.normpath(os.path.join(WORKSPACE_DIR, filename))
        # Проверяем, что итоговый путь внутри workspace
        if not full_path.startswith(os.path.normpath(WORKSPACE_DIR)):
            raise ValueError(f"🚫 Доступ запрещён: путь '{filename}' выходит за пределы workspace/")
        return full_path

    return os.path.join(WORKSPACE_DIR, clean_name)


def _parse_json_input(data):
    """
    Парсит JSON входные данные если они переданы как строка.
    Используется для совместимости с .invoke(json_string).
    """
    if isinstance(data, str):
        data_str = data.strip()
        if data_str.startswith('{') and data_str.endswith('}'):
            try:
                return json.loads(data_str)
            except json.JSONDecodeError:
                # Это не JSON, может быть просто строка
                return data
    return data


@tool
def write_file(filename: str, content: str) -> str:
    """Записывает файл в рабочую директорию workspace/. Параметры: filename (имя файла) и content (содержимое)."""

    try:
        # Парсим входные данные, если они переданы как JSON
        parsed_filename = _parse_json_input(filename)
        if isinstance(parsed_filename, dict):
            filename = parsed_filename.get('filename', '')
            content = parsed_filename.get('content', content)
        else:
            filename = parsed_filename
        
        # Дополнительная очистка
        filename = str(filename).strip() if filename else ""
        content = str(content) if content else ""
        
        if not filename:
            logger.error("WriteFile: имя файла не задано")
            return "❌ Ошибка: необходимо задать имя файла"
        
        _ensure_workspace()
        filepath = _safe_path(filename)

        # Создаём поддиректории, если нужно
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        logger.info(f"WriteFile: записан файл '{filename}' ({len(content)} символов) в {filepath}")
        return f"✅ Файл '{filename}' успешно записан в workspace/ ({len(content)} символов)."

    except ValueError as e:
        logger.warning(f"WriteFile: заблокирована попытка path-traversal: {filename}")
        return str(e)
    except Exception as e:
        logger.error(f"WriteFile: непредвиденная ошибка при сохранении '{filename}': {e}")
        return f"❌ Ошибка записи файла: {e}"


@tool
def read_file(filename: str) -> str:
    """Читает файл из рабочей директории workspace/. Вход: имя файла (строка). Пример: 'hello.py' """
    try:
        # Парсим входные данные, если они переданы как JSON
        parsed_filename = _parse_json_input(filename)
        if isinstance(parsed_filename, dict):
            filename = parsed_filename.get('filename', '')
        else:
            filename = parsed_filename
        
        # Дополнительная очистка
        filename = str(filename).strip().strip("'\"") if filename else ""
        
        if not filename:
            logger.error("ReadFile: имя файла не задано")
            return "❌ Ошибка: необходимо задать имя файла"
        
        _ensure_workspace()
        filepath = _safe_path(filename)

        if not os.path.exists(filepath):
            logger.warning(f"ReadFile: файл не найден: {filename} (путь: {filepath})")
            return f"❌ Ошибка: файл '{filename}' не найден в workspace/."

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        logger.info(f"ReadFile: прочитан файл '{filename}' ({len(content)} символов)")
        return content

    except ValueError as e:
        logger.warning(f"ReadFile: заблокирована попытка path-traversal: {filename}")
        return str(e)
    except Exception as e:
        logger.error(f"ReadFile: ошибка чтения '{filename}': {e}")
        return f"❌ Ошибка чтения файла: {e}"
