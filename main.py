"""
main.py — Веб-интерфейс DevAssistant на базе Gradio.

Предоставляет пользователю:
- Выбор LLM-провайдера (OpenAI, Gemini, Anthropic, Qwen, DeepSeek).
- Поле ввода задачи.
- Кнопку запуска.
- Область вывода результатов агента.
- Область просмотра промежуточных шагов (размышления).
- Область просмотра логов.
"""

import os
import gradio as gr
from agent.core import run_agent, get_available_providers, PROVIDERS
from utils.logger import logger, LOG_FILE

# Директория workspace для отображения созданных файлов
WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspace")

# Человекочитаемые имена провайдеров
PROVIDER_LABELS = {
    "gemini": "🎁 Google Gemini (Бесплатно)",
    "groq": "🎁 Groq (Бесплатно)",
    "openrouter": "🎁 OpenRouter (Бесплатно)",
    "openai": "💳 OpenAI (ChatGPT)",
    "anthropic": "💳 Anthropic (Claude)",
    "qwen": "💳 Qwen (Alibaba)",
    "deepseek": "💳 DeepSeek",
}


def process_task(task: str, provider: str):
    """
    Обрабатывает задачу пользователя через агента (Yields strings).
    """
    if not task.strip():
        yield "⚠️ Пожалуйста, введите описание задачи.", "", ""
        return

    # Извлекаем ключ провайдера из отображаемого имени
    provider_key = None
    for key, label in PROVIDER_LABELS.items():
        if label == provider:
            provider_key = key
            break
    if not provider_key:
        provider_key = provider.lower().strip()

    logger.info(f"UI: получена задача от пользователя: {task[:100]}...")
    logger.info(f"UI: выбранный провайдер: {provider_key}")

    # Запускаем агента (генератор)
    for result in run_agent(task, provider=provider_key):
        # Читаем лог-файл (последние 100 строк)
        log_content = ""
        try:
            if os.path.exists(LOG_FILE):
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                    log_content = "".join(lines[-100:])
        except Exception as e:
            log_content = f"Ошибка чтения лога: {e}"

        # Список созданных файлов в workspace
        files_info = ""
        if os.path.exists(WORKSPACE_DIR):
            files = os.listdir(WORKSPACE_DIR)
            if files:
                files_info = "\n\n📁 **Файлы в workspace/:**\n" + "\n".join(f"  • {f}" for f in files)

        output = result["output"] + files_info

        yield output, result["steps"], log_content


def list_workspace_files() -> str:
    """Возвращает список файлов в workspace/."""
    if not os.path.exists(WORKSPACE_DIR):
        return "Директория workspace/ пуста."

    files = os.listdir(WORKSPACE_DIR)
    if not files:
        return "Директория workspace/ пуста."

    result = []
    for f in files:
        filepath = os.path.join(WORKSPACE_DIR, f)
        size = os.path.getsize(filepath)
        result.append(f"📄 {f} ({size} байт)")

    return "\n".join(result)


def read_workspace_file(filename: str) -> str:
    """Читает содержимое файла из workspace/."""
    if not filename.strip():
        return "Введите имя файла."

    filepath = os.path.join(WORKSPACE_DIR, filename.strip())
    if not os.path.exists(filepath):
        return f"Файл '{filename}' не найден в workspace/."

    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def cancel_task() -> None:
    """Функция для отмены текущей задачи (заглушка для Gradio)."""
    pass


def get_provider_info(provider: str) -> str:
    """Возвращает информацию о выбранном провайдере."""
    provider_key = None
    for key, label in PROVIDER_LABELS.items():
        if label == provider:
            provider_key = key
            break
    if not provider_key:
        return ""

    cfg = PROVIDERS.get(provider_key, {})
    key_env = cfg.get("key_env", "")
    model = os.getenv(cfg.get("model_env", ""), cfg.get("default_model", ""))
    has_key = bool(os.getenv(key_env, "").strip())

    status = "✅ Ключ задан" if has_key else "❌ Ключ не задан"
    return f"**Модель:** {model}\n**Переменная:** `{key_env}`\n**Статус:** {status}"


# ============================================================
#  Gradio UI
# ============================================================

DESCRIPTION = """
# 🤖 DevAssistant Core

**Агентная система автоматизации задач разработчика**

Введите задачу на естественном языке, и ИИ-агент:
1. 📋 Составит план выполнения
2. 💻 Напишет код (Python)
3. 🧪 Создаст тесты (pytest)
4. ▶️ Запустит и проверит код
5. 🔄 Исправит ошибки (до 3 попыток)

> **Примеры задач:**
> - *«Напиши функцию factorial(n), которая считает факториал, и тесты к ней»*
> - *«Создай скрипт, который читает CSV и сортирует по колонке name»*
> - *«Напиши класс Stack с методами push, pop, peek и тесты»*
"""

# Формируем список провайдеров для выпадающего меню
all_provider_labels = list(PROVIDER_LABELS.values())
available = get_available_providers()

# По умолчанию выбираем первый доступный провайдер (у которого есть ключ)
default_label = all_provider_labels[0]
for key in available:
    if key in PROVIDER_LABELS:
        default_label = PROVIDER_LABELS[key]
        break

with gr.Blocks(
    title="DevAssistant Core",
) as app:

    gr.Markdown(DESCRIPTION)

    with gr.Row():
        with gr.Column(scale=3):
            # --- Выбор провайдера ---
            with gr.Row():
                provider_dropdown = gr.Dropdown(
                    choices=all_provider_labels,
                    value=default_label,
                    label="🧠 LLM-провайдер",
                    interactive=True,
                    scale=2,
                )
                provider_info = gr.Markdown(
                    value=get_provider_info(default_label),
                    label="Информация",
                )

            task_input = gr.Textbox(
                label="📝 Описание задачи",
                placeholder="Например: Напиши функцию для сортировки списка и тесты к ней...",
                lines=3,
            )
            with gr.Row():
                run_btn = gr.Button("🚀 Запустить агента", variant="primary", scale=2)
                cancel_btn = gr.Button("🛑 Отменить", variant="stop", scale=1)
                clear_btn = gr.Button("🗑️ Очистить", scale=1)

        with gr.Column(scale=1):
            gr.Markdown("### 📁 Workspace")
            files_display = gr.Textbox(
                label="Файлы",
                lines=5,
                interactive=False,
            )
            refresh_btn = gr.Button("🔄 Обновить список файлов")

            file_name_input = gr.Textbox(
                label="Имя файла для просмотра",
                placeholder="solution.py",
            )
            view_file_btn = gr.Button("👁️ Посмотреть файл")

    with gr.Tabs():
        with gr.TabItem("💡 Результат"):
            output_display = gr.Textbox(
                label="Ответ агента",
                lines=15,
                interactive=False,
            )

        with gr.TabItem("🧠 Размышления агента"):
            steps_display = gr.Textbox(
                label="Промежуточные шаги",
                lines=20,
                interactive=False,
            )

        with gr.TabItem("📊 Логи (audit)"):
            log_display = gr.Textbox(
                label="agent.log (последние записи)",
                lines=20,
                interactive=False,
            )

        with gr.TabItem("📄 Просмотр файла"):
            file_content_display = gr.Textbox(
                label="Содержимое файла",
                lines=20,
                interactive=False,
            )

    # --- Привязка событий ---
    provider_dropdown.change(
        fn=get_provider_info,
        inputs=[provider_dropdown],
        outputs=[provider_info],
    )

    run_event = run_btn.click(
        fn=process_task,
        inputs=[task_input, provider_dropdown],
        outputs=[output_display, steps_display, log_display],
    )

    cancel_btn.click(
        fn=cancel_task,
        cancels=[run_event],
    )

    clear_btn.click(
        fn=lambda: ("", "", "", ""),
        outputs=[output_display, steps_display, log_display, task_input],
    )

    refresh_btn.click(
        fn=list_workspace_files,
        outputs=[files_display],
    )

    view_file_btn.click(
        fn=read_workspace_file,
        inputs=[file_name_input],
        outputs=[file_content_display],
    )


if __name__ == "__main__":
    # Создаём workspace при старте
    os.makedirs(WORKSPACE_DIR, exist_ok=True)

    # Показываем доступные провайдеры
    available = get_available_providers()
    if available:
        logger.info(f"Доступные LLM-провайдеры: {available}")
    else:
        logger.warning("⚠️ Ни один API-ключ не задан в .env!")

    logger.info("Запуск DevAssistant Web UI...")
    app.launch(
        server_name="0.0.0.0",  # Доступен из Docker
        server_port=7860,
        share=False,
        theme=gr.themes.Soft(),
    )
