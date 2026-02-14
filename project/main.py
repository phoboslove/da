import sys
from pathlib import Path
from typing import List

from loaders.pdf_loader import extract_text_from_pdf
from loaders.txt_loader import extract_text_from_txt
from loaders.image_loader import extract_text_from_image
from summarizer import summarize_text


DOCS_DIR_NAME = "docs"
SUMMARY_FILENAME = "summary.txt"


def collect_documents_text(docs_path: Path) -> str:
    """
    Пройтись по папке с документами и собрать текст
    из всех поддерживаемых файлов в одну строку,
    с подробным логированием процесса.
    """
    if not docs_path.exists():
        raise FileNotFoundError(f"Папка с документами не найдена: {docs_path}")

    # Список файлов в папке (без подпапок)
    files: List[Path] = [
        p for p in sorted(docs_path.iterdir()) if p.is_file()
    ]
    print(f"Найдено файлов в папке docs: {len(files)}")

    text_fragments: List[str] = []

    # Итерируемся по файлам в папке docs
    for path in files:
        suffix = path.suffix.lower()

        try:
            if suffix == ".pdf":
                print(f"Чтение PDF: {path.name}")
                text_fragments.append(extract_text_from_pdf(path))
            elif suffix == ".txt":
                print(f"Чтение TXT: {path.name}")
                text_fragments.append(extract_text_from_txt(path))
            elif suffix in {".jpg", ".jpeg", ".png"}:
                print(f"Чтение изображения (OCR): {path.name}")
                text_fragments.append(extract_text_from_image(path))
            else:
                # Неподдерживаемые форматы просто пропускаем
                print(f"Пропуск (неподдерживаемый формат): {path.name}")
        except Exception as exc:
            # Логируем ошибку, но не прерываем обработку остальных файлов
            print(
                f"Ошибка при обработке файла {path.name}: {exc}",
                file=sys.stderr,
            )

    # Объединяем все фрагменты в один большой текст
    combined_text = "\n\n".join(fragment for fragment in text_fragments if fragment)
    print(f"Всего символов извлечено: {len(combined_text)}")

    return combined_text


def save_summary(summary: str, output_path: Path) -> None:
    """
    Сохранить итоговое summary в текстовый файл.
    """
    output_path.write_text(summary, encoding="utf-8")
    print(f"Summary успешно сохранено в файл: {output_path}")


def main() -> None:
    """
    Главная точка входа:
    - читает файлы из папки docs
    - собирает общий текст
    - отправляет его в LLM для суммаризации
    - сохраняет результат в summary.txt
    - выводит результат в консоль
    """
    base_dir = Path(__file__).resolve().parent
    docs_dir = base_dir / DOCS_DIR_NAME

    print(f"Папка с документами: {docs_dir}")

    all_text = collect_documents_text(docs_dir)

    if not all_text.strip():
        print("В папке docs не найден текст для суммаризации.")
        return

    print("\nОтправка текста в LLM для суммаризации...\n")

    try:
        summary = summarize_text(all_text)
    except Exception as exc:
        # Любая ошибка на этапе суммаризации не должна ронять программу
        print(f"Ошибка при суммаризации текста: {exc}", file=sys.stderr)
        return

    print("\n=== Итоговое summary папки документов ===\n")
    print(summary)

    summary_path = base_dir / SUMMARY_FILENAME
    save_summary(summary, summary_path)


if __name__ == "__main__":
    main()

