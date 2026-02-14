"""
Загрузчик обычных текстовых файлов (.txt).
"""

from pathlib import Path
from typing import Union


def extract_text_from_txt(path: Union[str, Path]) -> str:
    """
    Прочитать текст из TXT-файла.

    :param path: Путь к текстовому файлу.
    :return: Содержимое файла.
    """
    txt_path = Path(path)
    if not txt_path.exists():
        raise FileNotFoundError(f"TXT файл не найден: {txt_path}")

    # Открываем файл в кодировке UTF-8
    return txt_path.read_text(encoding="utf-8", errors="ignore")

