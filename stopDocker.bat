@echo off
REM stopDocker.bat - Скрипт для остановки DevAssistant Core контейнера

setlocal enabledelayedexpansion

echo.
echo ================================================
echo     DevAssistant Core - Docker Stopper
echo ================================================
echo.

REM Проверяем, запущен ли контейнер
docker ps | findstr "devassistant-core" >nul 2>&1
if errorlevel 1 (
    echo Контейнер devassistant-core не запущен.
    echo.
    echo Проверяем остановленные контейнеры...
    docker ps -a | findstr "devassistant-core" >nul 2>&1
    if not errorlevel 1 (
        echo Найден остановленный контейнер.
    ) else (
        echo Контейнер не найден.
    )
    echo.
    pause
    exit /b 0
)

echo Остановка контейнера devassistant-core...
docker-compose down

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✓ Контейнер успешно остановлен!
    echo.
) else (
    echo.
    echo ERROR: Произошла ошибка при остановке контейнера!
    echo.
    pause
)

endlocal
