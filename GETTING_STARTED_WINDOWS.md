# 🚀 Быстрый старт на Windows

## Требования

- **Windows 10/11** (64-bit)
- **Docker Desktop for Windows** ([скачать](https://www.docker.com/products/docker-desktop))
- **Git** (опционально, для клонирования)

## Установка

### Шаг 1: Установи Docker Desktop

1. Скачай [Docker Desktop](https://www.docker.com/products/docker-desktop)
2. Запусти установщик и следуй инструкциям
3. После установки перезагрузи компьютер
4. Запусти Docker Desktop (появится значок в трее)

### Шаг 2: Клонируй/распакуй проект

```bash
# Если используешь Git:
git clone <repository-url>
cd devassistant-core

# Или просто распакуй архив
# Перейди в папку проекта
```

### Шаг 3: Настрой API-ключ

1. Открой файл `.env.example`:
   ```
   LLM_PROVIDER=openai
   OPENAI_API_KEY=sk-proj-...  # ← сюда вставь свой ключ
   GEMINI_API_KEY=...
   ...
   ```

2. Сохрани как `.env` в корне проекта

3. Получи API-ключ:
   - **OpenAI**: https://platform.openai.com/api-keys (рекомендуется)
   - **Google Gemini**: https://ai.google.dev/ (бесплатно)
   - **Groq**: https://console.groq.com/ (бесплатно)

## Запуск

### Способ 1: Двойной клик (самый простой)

1. Убедись, что **Docker Desktop запущен** (значок в трее)
2. Найди файл `startDocker.bat` в папке проекта
3. **Двойной клик** по нему
4. Подожди, пока загрузится приложение (~2-3 минуты)
5. Открой в браузере: **http://localhost:7860**

### Способ 2: Command Prompt

```cmd
# Перейди в папку проекта
cd C:\путь\к\проекту

# Запусти скрипт
startDocker.bat
```

### Способ 3: PowerShell

```powershell
cd C:\Users\user\Desktop\project
.\startDocker.bat
```

## Использование

1. Открой браузер: **http://localhost:7860**
2. Выбери LLM-провайдера из выпадающего списка
3. Введи задачу на русском (или английском):
   - *"Напиши функцию для сортировки списка и тесты к ней"*
   - *"Создай класс Stack с методами push/pop"*
   - *"Сгенерируй 10 случайных чисел и сохрани в CSV"*
4. Нажми **"Запустить агента" 🚀**
5. Смотри результаты в табах:
   - **Результат** — финальный ответ агента
   - **Размышления** — пошаговые рассуждения
   - **Логи** — детали выполнения

## Управление контейнером

### Остановить контейнер

```batch
stopDocker.bat
```

Или в PowerShell:
```powershell
docker-compose down
```

### Посмотреть логи в реальном времени

```batch
logsDocker.bat
```

Или в PowerShell:
```powershell
docker logs -f devassistant-core
```

### Перезагрузить контейнер

```batch
REM Остановить
stopDocker.bat

REM Стартовать заново
startDocker.bat
```

## Полезные команды

| Команда | Описание |
|---------|---------|
| `startDocker.bat` | Запустить контейнер |
| `stopDocker.bat` | Остановить контейнер |
| `logsDocker.bat` | Смотреть логи |
| `makefile.bat help` | Показать все доступные команды |
| `makefile.bat test` | Запустить unit-тесты |
| `makefile.bat shell` | Открыть shell контейнера |

## Решение проблем

### ❌ "Docker не установлен"

**Решение:** Установи [Docker Desktop](https://www.docker.com/products/docker-desktop) и перезагрузиься.

### ❌ "Docker daemon не запущен"

**Решение:** Запусти **Docker Desktop** (должен быть значок в трее Windows):
1. Нажми **Windows + R**
2. Введи `%AppData%\Microsoft\Windows\Start Menu\Programs\Docker\Docker Desktop.lnk`
3. Нажми Enter

Или просто найди иконку Docker в меню "Пуск".

### ❌ "Порт 7860 уже занят"

**Решение:** Останови другой процесс на этом порту или используй другой порт в `docker-compose.yml`:
```yaml
ports:
  - "7861:7860"  # Используй 7861 вместо 7860
```

Тогда открой: **http://localhost:7861**

### ❌ "API-ключ неверный"

**Решение:**
1. Проверь, что ты скопировал ключ правильно (без пробелов)
2. Убедись, что ключ актуален и имеет права доступа
3. Проверь файл `.env`:
   ```
   OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
   ```
4. Пересоздай контейнер:
   ```batch
   stopDocker.bat
   startDocker.bat
   ```

### ❌ Контейнер не запускается / ошибка при сборке

**Решение:**
1. Обновить образ Docker:
   ```batch
   docker pull python:3.11-slim
   ```

2. Очистить и пересобрать:
   ```batch
   makefile.bat clean
   startDocker.bat
   ```

3. Посмотреть полные логи ошибки:
   ```bash
   docker-compose up --build
   ```

## Структура файлов

```
devassistant-core/
├── startDocker.bat         ← Запуск контейнера (для Windows)
├── stopDocker.bat          ← Остановка контейнера (для Windows)
├── logsDocker.bat          ← Просмотр логов (для Windows)
├── makefile.bat            ← Дополнительные команды
├── docker-compose.yml      ← Конфиг Docker
├── Dockerfile              ← Образ контейнера
├── main.py                 ← Точка входа (Gradio UI)
├── agent/                  ← Ядро агента
│   ├── core.py
│   ├── prompts.py
│   └── tools/
├── workspace/              ← Результаты работы агента
├── .env.example            ← Шаблон переменных окружения
├── .env                    ← Твои API-ключи (не коммитить!)
├── requirements.txt        ← Зависимости Python
└── README.md               ← Полная документация
```

## Следующие шаги

1. ✅ Установи Docker Desktop
2. ✅ Создай `.env` с API-ключом
3. ✅ Запусти `startDocker.bat`
4. ✅ Открой http://localhost:7860
5. ✅ Начни использовать агента!

## Контакты и поддержка

Если возникли проблемы:
1. Посмотри раздел "Решение проблем" выше
2. Проверь логи: `logsDocker.bat`
3. Прочитай полную документацию в README.md

---

**Успешного использования!** 🎉
