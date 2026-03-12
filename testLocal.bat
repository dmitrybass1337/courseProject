@echo off
REM testLocal.bat - Запуск DevAssistant локально без Docker (для тестирования)

setlocal enabledelayedexpansion

echo.
echo ================================================
echo     DevAssistant Core - Local Test Mode
echo ================================================
echo.

REM Проверяем Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python не установлен!
    echo Скачайте Python с https://www.python.org/
    echo.
    pause
    exit /b 1
)

echo ✓ Python найден
python --version

REM Проверяем .env
if not exist ".env" (
    echo WARNING: Файл .env не найден!
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo ✓ Файл .env создан из .env.example
        echo ВАЖНО: Отредактируйте .env и добавьте ваши API ключи!
    ) else (
        echo ERROR: Файл .env.example не найден!
        echo.
        pause
        exit /b 1
    )
    echo.
)

REM Проверяем requirements.txt
if not exist "requirements.txt" (
    echo ERROR: Файл requirements.txt не найден!
    echo.
    pause
    exit /b 1
)

echo Установка зависимостей...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo WARNING: Некоторые зависимости не установлены
    echo Продолжаем...
)

echo.
echo Запуск DevAssistant Core локально...
echo Приложение будет доступно по адресу:
echo   http://localhost:7860
echo.
echo Для остановки нажмите Ctrl+C
echo ================================================
echo.

python main.py

endlocal
