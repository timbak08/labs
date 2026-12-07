import random
import math
import csv
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image
INPUT_FILE = "image.bmp"
folder = Path("results_10_3")
folder.mkdir(exist_ok=True)


def entropy(data):
    freq = Counter(data)
    n = len(data)
    return -sum(
        (count / n) * math.log2(count / n)
        for count in freq.values()
    )


def replace_bits(data, stage, seed=2026):
    rng = random.Random(seed)
    result = bytearray(data)
    n = len(result)
    # Каждая ступень соответствует 6.25%
    # от всех битов изображения.
    full_bits = stage // 2
    half_bit = stage % 2
    # Заменяем full_bits младших битов
    # во всех байтах.
    if full_bits > 0:
        mask = (1 << full_bits) - 1
        for i in range(n):
            random_bits = rng.getrandbits(full_bits)
            result[i] = (
                (result[i] & (255 ^ mask)) | random_bits
            )
    # Ещё один бит заменяем в половине байтов.
    if half_bit:
        positions = rng.sample(range(n), n // 2)
        bit_mask = 1 << full_bits
        for i in positions:
            random_bit = rng.getrandbits(1)
            result[i] = (
                (result[i] & (255 ^ bit_mask))
                | (random_bit << full_bits)
            )
    return bytes(result)


image = Image.open(INPUT_FILE).convert("RGB")
width, height = image.size
original = image.tobytes()
percentages = []
entropies = []
rows = []

for stage in range(17):
    percent = stage * 6.25
    modified = replace_bits(original, stage)
    h = entropy(modified)
    percentages.append(percent)
    entropies.append(h)
    rows.append([
        percent,
        round(h, 5)
    ])
    print(f"Заполненность: {percent:.2f}%")
    print(f"Энтропия: {h:.5f} бит/байт\n")
    if stage in [0, 4, 8, 12, 16]:
        new_image = Image.frombytes(
            "RGB", (width, height), modified
        )
        filename = folder / f"image_{int(percent)}.bmp"
        new_image.save(filename)


with open(folder / "results.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Степень заполненности (%)",
        "Энтропия (бит/байт)"
    ])
    writer.writerows(rows)


plt.figure(figsize=(9, 5))
plt.plot(percentages, entropies, marker="o")
plt.xlabel("Степень заполненности (%)")
plt.ylabel("Энтропия (бит/байт)")
plt.title("Зависимость энтропии от заполненности")
plt.axhline(
    y=8,
    linestyle="--",
    label="Максимальная энтропия"
)
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig(folder / "entropy.png", dpi=150)
plt.close()
print("Таблица, график и BMP-файлы созданы!")
