import random
from pathlib import Path
from PIL import Image
INPUT_FILE = "image.bmp"
folder = Path("results_10_1")
folder.mkdir(exist_ok=True)


def replace_bits(data, k):
    result = bytearray()
    mask = (1 << k) - 1
    for value in data:
        random_bits = random.getrandbits(k)
        new_value = (value & (255 ^ mask)) | random_bits
        result.append(new_value)
    return bytes(result)


image = Image.open(INPUT_FILE).convert("RGB")
width, height = image.size
original = image.tobytes()
random.seed(2026)
print("Размер изображения:", width, "x", height)
for k in range(1, 9):
    modified = replace_bits(original, k)
    new_image = Image.frombytes(
        "RGB", (width, height), modified
    )
    filename = folder / f"lsb_{k}_bits.bmp"
    new_image.save(filename)
    print(f"Заменено младших битов: {k}")
    print(f"Файл: {filename}")
print("\nВсе 8 BMP-файлов созданы!")
