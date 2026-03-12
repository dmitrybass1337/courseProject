"""
agent/tools/pip_installer.py — Инструмент для установки Python-пакетов.

Позволяет агенту устанавливать недостающие зависимости через pip.
Установка ограничена 60-секундным таймаутом.
"""

import subprocess
from langchain.tools import tool
from utils.logger import logger

# Максимальное время установки пакета (секунды)
INSTALL_TIMEOUT = 60

# Список запрещённых пакетов (потенциально опасных)
BLOCKED_PACKAGES = {"os", "sys", "shutil", "subprocess", "ctypes", "socket"}


@tool
def pip_install(package_name: str) -> str:
    """Устанавливает Python-пакет через pip. Вход: имя пакета (строка). Пример: 'pandas' или 'requests==2.31.0'."""
    import json
    
    # Обработка случаев, когда параметр передаётся как JSON строка
    if isinstance(package_name, str) and package_name.startswith('{'):
        try:
            data = json.loads(package_name)
            package_name = data.get('package_name', '')
        except json.JSONDecodeError:
            pass  # Если это не JSON, используем как имя пакета
    
    package_name = package_name.strip().strip("'\"")

    if not package_name:
        return "Ошибка: имя пакета не может быть пустым."

    # Извлекаем имя пакета без версии для проверки безопасности
    base_name = package_name.split("==")[0].split(">=")[0].split("<=")[0].split("[")[0].lower()

    if base_name in BLOCKED_PACKAGES:
        logger.warning(f"PipInstall: попытка установки заблокированного пакета: {package_name}")
        return f"🚫 Пакет '{package_name}' заблокирован из соображений безопасности."

    logger.info(f"PipInstall: установка пакета '{package_name}'...")

    try:
        result = subprocess.run(
            ["pip", "install", package_name],
            capture_output=True,
            text=True,
            timeout=INSTALL_TIMEOUT,
        )

        stdout = result.stdout.strip()
        stderr = result.stderr.strip()

        if result.returncode == 0:
            logger.info(f"PipInstall: пакет '{package_name}' успешно установлен")
            # Показываем краткий вывод (последние 3 строки)
            last_lines = stdout.split("\n")[-3:]
            return f"✅ Пакет '{package_name}' установлен.\n" + "\n".join(last_lines)
        else:
            logger.error(f"PipInstall: ошибка установки '{package_name}': {stderr}")
            return f"Ошибка установки '{package_name}':\n{stderr[-500:]}"

    except subprocess.TimeoutExpired:
        logger.error(f"PipInstall: таймаут установки '{package_name}'")
        return f"⏱️ Ошибка: установка '{package_name}' превысила лимит в {INSTALL_TIMEOUT} секунд."

    except Exception as e:
        logger.error(f"PipInstall: непредвиденная ошибка: {e}")
        return f"Ошибка: {e}"
