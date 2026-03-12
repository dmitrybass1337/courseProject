@echo off
REM startDocker.bat - Скрипт для запуска DevAssistant Core в Docker контейнере
REM Требуется: Docker Desktop установлен и запущен

setlocal enabledelayedexpansion

echo.
echo ================================================
echo     DevAssistant Core - Docker Launcher
echo ================================================
echo.

REM Проверяем, установлен ли Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker не установлен или не доступен!
    echo Пожалуйста, установите Docker Desktop с сайта: https://www.docker.com/products/docker-desktop
    echo.
    pause
    exit /b 1
)

echo ✓ Docker найден
docker --version

REM Проверяем, запущен ли Docker daemon
docker ps >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERROR: Docker daemon не запущен!
    echo Пожалуйста, запустите Docker Desktop перед запуском этого скрипта.
    echo.
    pause
    exit /b 1
)

echo ✓ Docker daemon запущен
echo.

REM Проверяем наличие .env файла
if not exist ".env" (
    echo WARNING: Файл .env не найден!
    echo Создаём .env на основе .env.example...
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo ✓ Файл .env создан из .env.example
        echo ВАЖНО: Отредактируйте .env и добавьте ваши API ключи!
    ) else (
        echo ERROR: Файл .env.example не найден!
        pause
        exit /b 1
    )
    echo.
)

REM Запускаем docker-compose
echo Запуск контейнера DevAssistant Core...
echo.

docker-compose up --build

REM Если команда успешно завершилась
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ================================================
    echo ✓ Контейнер успешно запущен!
    echo.
    echo Приложение доступно по адресу:
    echo   http://localhost:7860
    echo.
    echo Для остановки контейнера нажмите Ctrl+C
    echo ================================================
    echo.
) else (
    echo.
    echo ================================================
    echo ERROR: Произошла ошибка при запуске контейнера!
    echo ================================================
    echo.
    pause
)

endlocal
