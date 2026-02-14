"""
Конфигурация проекта: настройки для работы с OpenRouter API.
"""


# ВАЖНО:
# 1) Замените строку ниже на ваш реальный OpenRouter API ключ.
# 2) Не коммитьте реальный ключ в публичные репозитории.
OPENROUTER_API_KEY: str = "YOUR_OPENROUTER_API_KEY_HERE"

# Базовый URL для Chat Completions API OpenRouter
OPENROUTER_API_URL: str = "https://openrouter.ai/api/v1/chat/completions"

# Модель, которая будет использоваться для суммаризации
MODEL_NAME: str = "mistralai/mistral-7b-instruct"

