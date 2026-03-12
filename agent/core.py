"""
agent/core.py — Ядро агента DevAssistant.

Создаёт ReAct-агента на базе LangGraph с кастомными инструментами.
Поддерживает несколько LLM-провайдеров:
  - OpenAI (GPT-4o)
  - Google Gemini
  - Anthropic (Claude)
  - Qwen (DashScope)
  - DeepSeek

Основной компонент архитектуры (Блок 3, Модуль 3):
- Оркестрация вызовов инструментов.
- Контроль итераций (max 25 шагов).
- Обработка ошибок парсинга LLM.
"""

import os
from dotenv import load_dotenv

from langgraph.prebuilt import create_react_agent

from agent.prompts import SYSTEM_PROMPT
from agent.tools.file_tools import write_file, read_file
from agent.tools.code_executor import run_python
from agent.tools.pip_installer import pip_install
from utils.logger import logger

# Загружаем переменные окружения (.env файл)
load_dotenv()

# Конфигурация провайдеров: (env_key_for_api_key, default_model, base_url_or_None)
PROVIDERS = {
    "gemini": {
        "key_env": "GEMINI_API_KEY",
        "model_env": "GEMINI_MODEL",
        "default_model": "gemini-2.0-flash",
        "type": "gemini",
    },
    "groq": {
        "key_env": "GROQ_API_KEY",
        "model_env": "GROQ_MODEL",
        "default_model": "llama-3.3-70b-versatile",
        "type": "groq",
    },
    "openrouter": {
        "key_env": "OPENROUTER_API_KEY",
        "model_env": "OPENROUTER_MODEL",
        "default_model": "google/gemini-2.0-flash-lite-preview-02-05:free",
        "base_url": "https://openrouter.ai/api/v1",
        "type": "openai",
    },
    "openai": {
        "key_env": "OPENAI_API_KEY",
        "model_env": "OPENAI_MODEL",
        "default_model": "gpt-4o",
        "base_url": None,
        "type": "openai",
    },
    "anthropic": {
        "key_env": "ANTHROPIC_API_KEY",
        "model_env": "ANTHROPIC_MODEL",
        "default_model": "claude-sonnet-4-20250514",
        "type": "anthropic",
    },
    "qwen": {
        "key_env": "QWEN_API_KEY",
        "model_env": "QWEN_MODEL",
        "default_model": "qwen2.5-coder-32b-instruct",
        "base_url": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        "type": "openai",  # OpenAI-совместимый API
    },
    "deepseek": {
        "key_env": "DEEPSEEK_API_KEY",
        "model_env": "DEEPSEEK_MODEL",
        "default_model": "deepseek-coder",
        "base_url": "https://api.deepseek.com/v1",
        "type": "openai",  # OpenAI-совместимый API
    },
}


def get_available_providers() -> list[str]:
    """Возвращает список провайдеров, для которых задан API-ключ."""
    available = []
    for name, cfg in PROVIDERS.items():
        key = os.getenv(cfg["key_env"], "").strip()
        if key:
            available.append(name)
    return available


def _get_llm(provider: str | None = None):
    """
    Инициализирует и возвращает LLM для указанного провайдера.

    Args:
        provider: Имя провайдера (openai, gemini, anthropic, qwen, deepseek).
                  Если None — берёт из LLM_PROVIDER в .env.
    """
    if not provider:
        provider = os.getenv("LLM_PROVIDER", "openai").strip().lower()

    if provider not in PROVIDERS:
        raise ValueError(
            f"❌ Неизвестный провайдер: '{provider}'. "
            f"Доступны: {', '.join(PROVIDERS.keys())}"
        )

    cfg = PROVIDERS[provider]
    api_key = os.getenv(cfg["key_env"], "").strip()
    model_name = os.getenv(cfg["model_env"], cfg["default_model"])

    if not api_key:
        raise ValueError(
            f"❌ API-ключ для {provider} не задан! "
            f"Укажи {cfg['key_env']} в файле .env"
        )

    provider_type = cfg["type"]

    if provider_type == "openai":
        from langchain_openai import ChatOpenAI

        kwargs = dict(
            model=model_name,
            temperature=0,
            api_key=api_key,
            request_timeout=120,
        )
        base_url = cfg.get("base_url")
        if base_url:
            kwargs["base_url"] = base_url
        llm = ChatOpenAI(**kwargs)

    elif provider_type == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0,
            convert_system_message_to_human=True,
        )

    elif provider_type == "anthropic":
        from langchain_anthropic import ChatAnthropic

        llm = ChatAnthropic(
            model=model_name,
            anthropic_api_key=api_key,
            temperature=0,
            max_tokens=4096,
        )

    elif provider_type == "groq":
        from langchain_groq import ChatGroq

        llm = ChatGroq(
            model=model_name,
            api_key=api_key,
            temperature=0,
        )

    else:
        raise ValueError(f"Неизвестный тип провайдера: {provider_type}")

    logger.info(f"LLM инициализирован: провайдер={provider}, модель={model_name}")
    return llm


# --- Регистрация инструментов ---
TOOLS = [write_file, read_file, run_python, pip_install]


def create_agent(provider: str | None = None):
    """
    Создаёт и возвращает LangGraph ReAct-агента с набором инструментов.

    Args:
        provider: Имя LLM-провайдера. Если None — из .env.
    """
    llm = _get_llm(provider)

    tool_names = [t.name for t in TOOLS]
    logger.info(f"Инструменты загружены: {tool_names}")

    agent = create_react_agent(
        model=llm,
        tools=TOOLS,
        prompt=SYSTEM_PROMPT,
    )

    logger.info("ReAct-агент создан и готов к работе")
    return agent


def run_agent(task: str, provider: str | None = None):
    """
    Запускает агента для выполнения задачи (возвращает генератор).

    Args:
        task: Описание задачи на естественном языке.
        provider: Имя LLM-провайдера. Если None — из .env.

    Yields:
        dict с ключами:
            - 'output': текущий ответ агента
            - 'steps': список промежуточных шагов
            - 'log': полный лог выполнения
    """
    logger.info("=" * 60)
    logger.info(f"НОВАЯ ЗАДАЧА: {task}")
    logger.info(f"Провайдер: {provider or os.getenv('LLM_PROVIDER', 'openai')}")
    logger.info("=" * 60)

    try:
        agent = create_agent(provider)

        # Вызываем агента через stream() для пошагового получения результатов (стриминг)
        for event in agent.stream(
            {"messages": [{"role": "user", "content": task}]},
            config={"recursion_limit": 50},
            stream_mode="values"
        ):
            messages = event.get("messages", [])

            steps_log = []
            final_output = ""

            for i, msg in enumerate(messages):
                msg_type = msg.__class__.__name__

                if msg_type == "AIMessage":
                    content = getattr(msg, "content", "")
                    tool_calls = getattr(msg, "tool_calls", [])

                    if isinstance(content, str) and content.strip():
                        steps_log.append(f"--- Размышление ---\n{content}\n")
                        final_output = content
                    elif isinstance(content, list):
                        # Для некоторых моделей контент может быть списком
                        text_parts = [p.get("text", "") for p in content if isinstance(p, dict) and "text" in p]
                        text = "".join(text_parts)
                        if text.strip():
                            steps_log.append(f"--- Размышление ---\n{text}\n")
                            final_output = text

                    for tc in tool_calls:
                        steps_log.append(
                            f"--- Вызов инструмента ---\n"
                            f"Инструмент: {tc.get('name', '?')}\n"
                            f"Вход: {str(tc.get('args', ''))[:500]}\n"
                        )

                elif msg_type == "ToolMessage":
                    content = getattr(msg, "content", "")
                    name = getattr(msg, "name", "???")
                    steps_log.append(
                        f"--- Результат [{name}] ---\n{str(content)[:500]}\n"
                    )

            full_log = "\n".join(steps_log)
            # Отправляем в UI промежуточный результат!
            yield {
                "output": final_output or "Загрузка и планирование...",
                "steps": full_log,
                "log": full_log,
            }

        step_count = len([s for s in steps_log if "Вызов инструмента" in s])
        logger.info(f"Задача завершена. Вызовов инструментов: {step_count}")

    except Exception as e:
        error_msg = f"❌ Ошибка выполнения агента: {str(e)}"
        logger.error(error_msg, exc_info=True)
        yield {
            "output": error_msg,
            "steps": "",
            "log": error_msg,
        }
