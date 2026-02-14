"""
Модуль для взаимодействия с LLM через OpenRouter API.
Реализует ретраи, таймауты и fallback между моделями.
"""

import sys
import time
from typing import Any, Dict, List, Optional

import requests

from config import OPENROUTER_API_KEY, OPENROUTER_API_URL


class LLMError(Exception):
    """Кастомное исключение для ошибок, связанных с вызовом LLM."""


# Список моделей для использования: сначала основная, затем резервная
LLM_MODELS: List[str] = [
    "mistralai/mistral-7b-instruct",
    "meta-llama/llama-3-8b-instruct",
]

MAX_RETRIES: int = 3  # количество попыток для каждой модели
RETRY_DELAY_SEC: int = 5  # пауза между попытками в секундах
REQUEST_TIMEOUT_SEC: int = 60  # таймаут HTTP-запроса


def _build_headers() -> Dict[str, str]:
    """Сформировать заголовки для OpenRouter API."""
    return {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        # Рекомендуемые поля для OpenRouter
        "HTTP-Referer": "http://localhost",
        "X-Title": "Document Folder Summarizer",
    }


def _build_payload(prompt: str, model: str) -> Dict[str, Any]:
    """Сформировать тело запроса для конкретной модели."""
    return {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Ты — помощник, который делает краткие и точные суммаризации "
                    "документов на русском языке."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "temperature": 0.3,
    }


def _request_with_retries(prompt: str, model: str) -> str:
    """
    Выполнить запрос к OpenRouter с повторами для одной модели.

    Бросает LLMError, если после всех попыток не удалось получить корректный ответ.
    """
    headers = _build_headers()
    last_exception: Optional[BaseException] = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.post(
                OPENROUTER_API_URL,
                headers=headers,
                json=_build_payload(prompt, model),
                timeout=REQUEST_TIMEOUT_SEC,
            )

            # Проверяем коды, которые считаем временными
            status = response.status_code
            if status in (502, 429):
                raise LLMError(
                    f"Временная ошибка OpenRouter (HTTP {status}) для модели {model}."
                )

            response.raise_for_status()
            data = response.json()

            # Стандартный формат ответа (совместим с OpenAI API)
            content = data["choices"][0]["message"]["content"]
            return str(content).strip()

        except requests.Timeout as exc:
            last_exception = exc
            print(
                f"[LLM] Таймаут при обращении к модели {model} "
                f"(попытка {attempt}/{MAX_RETRIES})",
                file=sys.stderr,
            )
        except requests.RequestException as exc:
            # Любые сетевые ошибки и HTTP-ошибки
            last_exception = exc
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if status is not None:
                print(
                    f"[LLM] HTTP ошибка {status} для модели {model} "
                    f"(попытка {attempt}/{MAX_RETRIES}): {exc}",
                    file=sys.stderr,
                )
            else:
                print(
                    f"[LLM] Сетевая ошибка для модели {model} "
                    f"(попытка {attempt}/{MAX_RETRIES}): {exc}",
                    file=sys.stderr,
                )
        except LLMError as exc:
            last_exception = exc
            print(
                f"[LLM] Временная ошибка для модели {model} "
                f"(попытка {attempt}/{MAX_RETRIES}): {exc}",
                file=sys.stderr,
            )
        except (KeyError, IndexError, TypeError) as exc:
            # Неожиданный формат ответа — считаем фатальной ошибкой для этой модели
            raise LLMError(f"Неожиданный формат ответа LLM: {exc}") from exc

        # Если не последняя попытка — ждём и повторяем
        if attempt < MAX_RETRIES:
            time.sleep(RETRY_DELAY_SEC)

    # Если сюда дошли, все попытки для модели исчерпаны
    raise LLMError(
        f"Не удалось получить ответ от модели {model} после {MAX_RETRIES} попыток. "
        f"Последняя ошибка: {last_exception}"
    )


def ask_llm(prompt: str) -> str:
    """
    Отправляет запрос к LLM через OpenRouter и возвращает ответ в виде строки.

    Реализованы:
    - ретраи запросов (3 попытки на каждую модель);
    - пауза между попытками (5 секунд);
    - таймаут HTTP-запроса;
    - fallback: сначала mistralai/mistral-7b-instruct,
      затем meta-llama/llama-3-8b-instruct.

    Если после всех попыток ответ получить не удалось, возвращает
    понятное сообщение для пользователя.
    """
    if not OPENROUTER_API_KEY:
        raise LLMError(
            "OpenRouter API ключ не задан. "
            "Укажите его в файле config.py в переменной OPENROUTER_API_KEY."
        )

    last_error: Optional[str] = None

    for model in LLM_MODELS:
        try:
            print(f"[LLM] Используется модель: {model}", file=sys.stderr)
            return _request_with_retries(prompt, model)
        except LLMError as exc:
            last_error = str(exc)
            print(
                f"[LLM] Ошибка при работе с моделью {model}: {exc}. "
                "Пробуем следующую модель, если доступна.",
                file=sys.stderr,
            )
            continue

    # Если ни одна модель не смогла ответить — возвращаем понятное сообщение
    if last_error:
        print(
            f"[LLM] Все модели недоступны. Последняя ошибка: {last_error}",
            file=sys.stderr,
        )

    return "OpenRouter временно недоступен. Попробуйте позже."

