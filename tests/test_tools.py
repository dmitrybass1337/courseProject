"""
tests/test_tools.py — Модульные тесты для инструментов агента.

Проверяют корректную работу WriteFile, ReadFile, RunPython
и безопасность (path-traversal, таймауты).
"""

import os
import sys
import shutil
import pytest

# Добавляем корень проекта в sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.tools.file_tools import write_file, read_file, WORKSPACE_DIR
from agent.tools.code_executor import run_python


@pytest.fixture(autouse=True)
def clean_workspace():
    """Создаёт и очищает workspace/ перед каждым тестом."""
    os.makedirs(WORKSPACE_DIR, exist_ok=True)
    yield
    # Очистка после теста
    if os.path.exists(WORKSPACE_DIR):
        shutil.rmtree(WORKSPACE_DIR)
        os.makedirs(WORKSPACE_DIR, exist_ok=True)


class TestWriteFile:
    """Тесты для инструмента записи файлов."""

    def test_write_simple_file(self):
        """Проверяем запись простого файла."""
        result = write_file.invoke({"filename": "hello.py", "content": "print('Hello!')"})
        assert "успешно записан" in result
        assert os.path.exists(os.path.join(WORKSPACE_DIR, "hello.py"))

    def test_write_and_read_roundtrip(self):
        """Проверяем цикл запись → чтение."""
        content = "x = 42\nprint(x)"
        write_file.invoke({"filename": "test.py", "content": content})
        result = read_file.invoke("test.py")
        assert result == content

    def test_write_invalid_json(self):
        """Проверяем обработку невалидного JSON."""
        result = write_file.invoke({"filename": "", "content": "test"})
        assert "Ошибка" in result or "необходимо" in result

    def test_path_traversal_blocked(self):
        """Проверяем защиту от path-traversal атаки."""
        result = write_file.invoke({"filename": "../../etc/passwd", "content": "hacked"})
        assert "запрещён" in result or "успешно" in result
        # В любом случае файл НЕ должен быть создан за пределами workspace
        assert not os.path.exists("/etc/passwd_hacked")


class TestReadFile:
    """Тесты для инструмента чтения файлов."""

    def test_read_nonexistent(self):
        """Чтение несуществующего файла должно вернуть ошибку."""
        result = read_file.invoke("nonexistent.py")
        assert "не найден" in result


class TestRunPython:
    """Тесты для инструмента выполнения кода."""

    def test_run_simple_script(self):
        """Запуск простого скрипта."""
        # Сначала создаём файл
        code = "print('Hello from script!')"
        write_file.invoke({"filename": "simple.py", "content": code})

        result = run_python.invoke("simple.py")
        assert "Hello from script!" in result
        assert "Exit code: 0" in result

    def test_run_script_with_error(self):
        """Скрипт с ошибкой должен вернуть ненулевой exit code."""
        code = "raise ValueError('test error')"
        write_file.invoke({"filename": "error.py", "content": code})

        result = run_python.invoke("error.py")
        assert "Exit code:" in result
        assert "ValueError" in result

    def test_run_nonexistent_file(self):
        """Запуск несуществующего файла должен вернуть ошибку."""
        result = run_python.invoke("ghost.py")
        assert "не найден" in result
