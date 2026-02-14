import easyocr
import os

reader = easyocr.Reader(['ru', 'en'])

folder = "."  # текущая папка
all_text = ""

for file in os.listdir(folder):
    if file.endswith(".jpg") or file.endswith(".png") or file.endswith(".jpeg"):
        print(f"Читаю файл: {file}")
        result = reader.readtext(file, detail=0)
        text = "\n".join(result)
        all_text += "\n\n" + text

print("\n===== ВСЕ РАСПОЗНАНО =====\n")
print(all_text)
