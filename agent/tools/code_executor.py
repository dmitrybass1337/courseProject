"""
agent/tools/code_executor.py — Безопасное выполнение Python-кода.

Запускает скрипты из workspace/ через subprocess с таймаутом.
Полностью изолирован: при работе в Docker контейнере код уже
находится в sandbox-среде (Блок 4: безопасность и контроль).
"""

import subprocess
import os
from langchain.tools import tool
from utils.logger import logger

WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workspace")

# Максимальное время выполнения скрипта (секунды)
EXECUTION_TIMEOUT = 30


@tool
def run_python(filename: str) -> str:
    """Выполняет Python-скрипт из рабочей директории workspace/. Вход: имя файла (строка). Пример: 'test_solution.py'. Для запуска pytest используй: 'pytest test_solution.py' (передай как имя файла, 'pytest' будет обработан автоматически)."""
    import json
    
    # Обработка случаев, когда параметр передаётся как JSON строка
    if isinstance(filename, str) and filename.startswith('{'):
        try:
            data = json.loads(filename)
            filename = data.get('filename', '')
        except json.JSONDecodeError:
            pass  # Если это не JSON, используем как имя файла
    
    filename = filename.strip().strip("'\"")
    
    if not filename:
        return "❌ Ошибка: необходимо задать имя файла"

    # Поддержка запуска pytest напрямую
    if filename.startswith("pytest "):
        test_file = filename.replace("pytest ", "").strip()
        filepath = os.path.join(WORKSPACE_DIR, test_file)
        cmd = ["python", "-m", "pytest", filepath, "-v"]
    elif filename.startswith("-m pytest"):
        test_file = filename.replace("-m pytest", "").strip()
        filepath = os.path.join(WORKSPACE_DIR, test_file)
        cmd = ["python", "-m", "pytest", filepath, "-v"]
    else:
        filepath = os.path.join(WORKSPACE_DIR, filename)
        cmd = ["python", filepath]

    # Проверяем, что файл существует
    target_file = filepath
    if not os.path.exists(target_file):
        logger.warning(f"RunPython: файл не найден: {filename}")
        return f"Ошибка: файл '{filename}' не найден в workspace/."

    logger.info(f"RunPython: запуск '{filename}' (таймаут: {EXECUTION_TIMEOUT}с)")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=EXECUTION_TIMEOUT,
            cwd=WORKSPACE_DIR,
            env={**os.environ, "PYTHONPATH": WORKSPACE_DIR},
        )

        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        exit_code = result.returncode

        # Формируем отчёт о выполнении
        output_parts = [f"Exit code: {exit_code}"]
        if stdout:
            output_parts.append(f"STDOUT:\n{stdout}")
        if stderr:
            output_parts.append(f"STDERR:\n{stderr}")

        output = "\n\n".join(output_parts)

        if exit_code == 0:
            logger.info(f"RunPython: '{filename}' выполнен успешно")
        else:
            logger.warning(f"RunPython: '{filename}' завершился с ошибкой (код {exit_code})")

        logger.debug(f"RunPython вывод:\n{output}")
        return output

    except subprocess.TimeoutExpired:
        logger.error(f"RunPython: таймаут ({EXECUTION_TIMEOUT}с) превышен для '{filename}'")
        return f"⏱️ Ошибка: скрипт '{filename}' превысил лимит времени ({EXECUTION_TIMEOUT}с) и был остановлен."

    except Exception as e:
        logger.error(f"RunPython: непредвиденная ошибка: {e}")
        return f"Ошибка выполнения: {e}"
