@echo off
REM logsDocker.bat - Просмотр логов контейнера DevAssistant Core

setlocal enabledelayedexpansion

echo.
echo ================================================
echo     DevAssistant Core - Docker Logs Viewer
echo ================================================
echo.

REM Проверяем, запущен ли контейнер
docker ps | findstr "devassistant-core" >nul 2>&1
if errorlevel 1 (
    echo ERROR: Контейнер devassistant-core не запущен!
    echo Запустите контейнер с помощью startDocker.bat
    echo.
    pause
    exit /b 1
)

echo Выводим логи контейнера (последние 50 строк)...
echo Нажмите Ctrl+C для выхода
echo.

docker logs -f --tail 50 devassistant-core

endlocal
