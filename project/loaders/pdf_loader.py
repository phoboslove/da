"""
Загрузчик PDF-документов с использованием PyMuPDF (fitz).
"""

from pathlib import Path
from typing import Union, List

import fitz  # PyMuPDF


def extract_text_from_pdf(path: Union[str, Path]) -> str:
    """
    Извлечь текст из PDF-файла.

    :param path: Путь к PDF-файлу.
    :return: Извлечённый текст.
    """
    pdf_path = Path(path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF файл не найден: {pdf_path}")

    text_parts: List[str] = []

    # Открываем документ через PyMuPDF
    with fitz.open(pdf_path) as doc:
        for page in doc:
            # Получаем текст страницы
            page_text = page.get_text()
            if page_text:
                text_parts.append(page_text)

    # Объединяем текст всех страниц
    return "\n".join(text_parts)

