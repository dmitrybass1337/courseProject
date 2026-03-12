FROM python:3.11-slim

# Метаданные образа
LABEL maintainer="DevAssistant Diploma Project"
LABEL description="ИИ-агент для автоматизации задач разработчика"

# Переменные окружения
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Устанавливаем зависимости отдельным слоем для кеширования
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Копируем исходный код проекта
COPY . .

# Создаём рабочую директорию для агента
RUN mkdir -p /app/workspace

# Открываем порт Gradio
EXPOSE 7860

# Запускаем приложение
CMD ["python", "main.py"]
