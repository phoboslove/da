"""
Модуль для суммаризации текста при помощи LLM.
"""

from typing import List

from llm import ask_llm, LLMError


def _chunk_text(text: str, max_chars: int = 12000) -> List[str]:
    """
    Разбить очень длинный текст на части по max_chars символов.

    Это помогает избежать превышения контекста модели.
    """
    text = text or ""
    if len(text) <= max_chars:
        return [text]

    chunks: List[str] = []
    start = 0

    while start < len(text):
        end = min(len(text), start + max_chars)
        chunks.append(text[start:end])
        start = end

    return chunks


def _summarize_chunk(chunk: str) -> str:
    """
    Сделать краткое summary для одного фрагмента текста.
    """
    prompt = (
        "Сделай краткое summary этого фрагмента документов на русском языке. "
        "Сосредоточься только на ключевых идеях и темах.\n\n"
        "Текст фрагмента:\n"
        f"{chunk}"
    )
    return ask_llm(prompt)


def summarize_text(text: str) -> str:
    """
    Сформировать промпт для LLM и сделать общее summary всего текста.

    Если текст слишком большой, он разбивается на части:
    - сначала суммаризируются отдельные фрагменты
    - затем формируется итоговое summary по сумме фрагментов
    """
    if not text or not text.strip():
        return "Не найден текст для суммаризации."

    # Разбиваем текст на куски, чтобы не перегружать контекст модели
    chunks = _chunk_text(text)

    # Если текст достаточно короткий — сразу отправляем его в модель
    if len(chunks) == 1:
        full_prompt = (
            "Ты анализируешь папку документов.\n"
            "Сделай общее структурированное summary по всему предоставленному тексту.\n\n"
            "Разделы:\n"
            "- Главная тема документов\n"
            "- Тип документов\n"
            "- Основные разделы\n"
            "- Ключевые идеи\n"
            "- Итоговое резюме\n\n"
            "Пиши кратко и по делу на русском языке.\n\n"
            "Текст документов:\n"
            f"{chunks[0]}"
        )
        return ask_llm(full_prompt)

    # Если текст очень большой — сначала суммаризируем отдельные фрагменты
    partial_summaries: List[str] = []
    for idx, chunk in enumerate(chunks, start=1):
        try:
            print(f"Суммаризация фрагмента {idx}/{len(chunks)}...")
            partial_summary = _summarize_chunk(chunk)
            partial_summaries.append(partial_summary)
        except LLMError as exc:
            # Если один из фрагментов не суммаризировался, продолжаем с остальными
            print(f"Ошибка при суммаризации фрагмента {idx}: {exc}")
            continue

    if not partial_summaries:
        return "Не удалось получить суммаризацию ни для одного фрагмента текста."

    # Теперь делаем итоговое summary по сумме фрагментов
    combined_partial = "\n\n".join(partial_summaries)

    final_prompt = (
        "Ты анализируешь папку документов.\n"
        "Ниже приведены суммаризации отдельных фрагментов большой коллекции документов.\n"
        "На их основе сделай ОБЩЕЕ структурированное summary всей папки.\n\n"
        "Разделы:\n"
        "- Главная тема документов\n"
        "- Тип документов\n"
        "- Основные разделы\n"
        "- Ключевые идеи\n"
        "- Итоговое резюме\n\n"
        "Пиши кратко и по делу на русском языке.\n\n"
        "Суммаризации фрагментов:\n"
        f"{combined_partial}"
    )

    return ask_llm(final_prompt)

