REM makefile.bat — Makefile-подобный скрипт для быстрых команд
REM Использование: makefile help

@echo off
setlocal enabledelayedexpansion

if "%1"=="" goto help
if "%1"=="help" goto help
if "%1"=="build" goto build
if "%1"=="up" goto up
if "%1"=="down" goto down
if "%1"=="logs" goto logs
if "%1"=="clean" goto clean
if "%1"=="test" goto test
if "%1"=="shell" goto shell

echo Unknown command: %1
goto help

:help
echo.
echo Available commands:
echo.
echo   makefile build      - Build Docker image
echo   makefile up         - Start containers
echo   makefile down       - Stop containers
echo   makefile logs       - View container logs
echo   makefile clean      - Remove containers and images
echo   makefile test       - Run unit tests
echo   makefile shell      - Open shell in container
echo   makefile help       - Show this help
echo.
goto :eof

:build
echo Building Docker image...
docker-compose build
goto :eof

:up
echo Starting containers...
docker-compose up -d
echo.
echo DevAssistant is running at http://localhost:7860
goto :eof

:down
echo Stopping containers...
docker-compose down
goto :eof

:logs
echo Showing logs...
docker logs -f devassistant-core
goto :eof

:clean
echo Removing containers and images...
docker-compose down --volumes
echo.
echo Containers and images removed.
goto :eof

:test
echo Running tests...
python -m pytest tests/ -v
goto :eof

:shell
echo Opening shell in container...
docker exec -it devassistant-core /bin/bash
goto :eof

endlocal
