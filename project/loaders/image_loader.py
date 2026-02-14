"""
Загрузчик изображений с использованием EasyOCR для OCR (распознавание текста).
Добавлена устойчивая обработка ошибок: при проблемах с чтением файла
или распознаванием текста изображение пропускается, а программа не падает.
"""

import sys
from pathlib import Path
from typing import Union, Optional, List

import easyocr


# Глобальный reader, чтобы не пересоздавать его для каждого файла
_reader: Optional[easyocr.Reader] = None


def _get_reader() -> easyocr.Reader:
    """
    Ленивая инициализация EasyOCR Reader.

    По умолчанию используется русский и английский языки.
    """
    global _reader
    if _reader is None:
        # gpu=False — чтобы работало и без GPU (через CPU)
        _reader = easyocr.Reader(["ru", "en"], gpu=False)
    return _reader


def extract_text_from_image(path: Union[str, Path]) -> str:
    """
    Извлечь текст с изображения (JPG/PNG) при помощи EasyOCR.

    Если изображение не удалось прочитать или распознать,
    файл тихо пропускается (возвращается пустая строка),
    а основная программа продолжает работу.
    """
    image_path = Path(path)
    if not image_path.exists():
        # Сообщаем в stderr и пропускаем файл
        print(f"Изображение не найдено: {image_path}", file=sys.stderr)
        return ""

    reader = _get_reader()

    try:
        # detail=0 — возвращает только текст, без координат
        results: List[str] = reader.readtext(str(image_path), detail=0)
    except Exception as exc:
        # Любая ошибка OCR / OpenCV не должна ронять программу
        print(
            f"Не удалось распознать текст на изображении {image_path}: {exc}",
            file=sys.stderr,
        )
        return ""

    # Объединяем распознанные строки в один текст
    return "\n".join(results)

