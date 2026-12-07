import random
import csv
import heapq
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image
INPUT_FILE = "image.bmp"
folder = Path("results_10_2")
folder.mkdir(exist_ok=True)


def replace_lsb(data, percent, seed=2026):
    rng = random.Random(seed)
    result = bytearray(data)
    count = round(len(data) * percent / 100)
    positions = rng.sample(range(len(data)), count)
    for i in positions:
        bit = rng.getrandbits(1)
        result[i] = (result[i] & 254) | bit
    return bytes(result)


def huffman_size(data):
    freq = Counter(data)
    heap = list(freq.values())
    heapq.heapify(heap)
    if len(heap) == 1:
        return (len(data) + 7) // 8
    total_bits = 0
    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        total_bits += a + b
        heapq.heappush(heap, a + b)
    return (total_bits + 7) // 8

image = Image.open(INPUT_FILE).convert("RGB")
original = image.tobytes()
original_size = len(original)
percentages = list(range(0, 101, 10))
coefficients = []
rows = []
for percent in percentages:
    modified = replace_lsb(original, percent)
    compressed_size = huffman_size(modified)
    k = original_size / compressed_size
    coefficients.append(k)
    rows.append([
        percent,
        original_size,
        compressed_size,
        round(k, 5)
    ])
    print(f"\nЗаполненность: {percent}%")
    print(f"Исходный размер: {original_size} байт")
    print(f"После Хаффмана: {compressed_size} байт")
    print(f"Коэффициент сжатия: {k:.5f}")


with open(folder / "results.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Заполненность (%)",
        "Исходный размер",
        "Размер после Хаффмана",
        "Коэффициент сжатия"
    ])
    writer.writerows(rows)
plt.figure(figsize=(9, 5))
plt.plot(percentages, coefficients, marker="o")
plt.xlabel("Степень заполненности (%)")
plt.ylabel("Коэффициент сжатия")
plt.title("Зависимость сжатия от заполненности")
plt.grid(True)
plt.tight_layout()
plt.savefig(folder / "compression.png", dpi=150)
plt.close()
print("\nТаблица и график сохранены!")
