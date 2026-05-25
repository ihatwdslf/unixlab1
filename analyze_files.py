import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# діапазони розмірів і підписи для графіка
RANGES = [
    (0, 0,            "0 B\n(порожні)"),
    (1, 1_024,        "1 B –\n1 KB"),
    (1_024, 10_240,   "1 KB –\n10 KB"),
    (10_240, 102_400, "10 KB –\n100 KB"),
    (102_400, 1_048_576,   "100 KB –\n1 MB"),
    (1_048_576, 10_485_760,"1 MB –\n10 MB"),
    (10_485_760, 104_857_600, "10 MB –\n100 MB"),
    (104_857_600, float("inf"), "> 100 MB"),
]

COLORS = [
    "#888780", "#378ADD", "#1D9E75", "#534AB7",
    "#D85A30", "#BA7517", "#3B6D11", "#A32D2D",
]

# функція для виводу розміру у читабельному вигляді
def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"

# читаємо файл
sizes = []
with open("result.txt", encoding="utf-16-le", errors="replace") as f:
    for line in f:
        line = line.strip().lstrip("\ufeff")
        if not line:
            continue
        try:
            sizes.append(int(line))
        except ValueError:
            pass

# перетворюємо список у масив
sizes = np.array(sizes, dtype=np.int64)

# рахуємо скільки файлів потрапляє в кожен діапазон
counts = []
for lo, hi, _ in RANGES:
    if lo == 0 and hi == 0:
        counts.append(int((sizes == 0).sum()))
    elif hi == float("inf"):
        counts.append(int((sizes >= lo).sum()))
    else:
        counts.append(int(((sizes >= lo) & (sizes < hi)).sum()))

# виводимо загальну статистику
total = len(sizes)
print(f"{'Загальна кількість файлів:':<35} {total:>12,}")
print(f"{'Мінімальний розмір:':<35} {human(float(sizes.min())):>12}")
print(f"{'Максимальний розмір:':<35} {human(float(sizes.max())):>12}")
print(f"{'Медіана:':<35} {human(float(np.median(sizes))):>12}")
print(f"{'Середнє значення:':<35} {human(float(sizes.mean())):>12}")

print("\n Розподіл за діапазонами\n")
print(f"  {'Діапазон':<22} {'Кількість':>10}  {'%':>6}")
for (lo, hi, label), cnt in zip(RANGES, counts):
    pct = cnt / total * 100
    print(f"  {label.replace(chr(10), ' '):<22} {cnt:>10,}  {pct:>5.1f}%")

nz = sizes[sizes > 0]
upper = np.sort(nz)[int(0.85 * len(nz))]
actual_pct = (nz <= upper).sum() / total * 100
print(f"\nПереважна більшість файлів ({actual_pct:.1f}%) має розміри")
print(f"від 1 байта до {human(float(upper))}.")

# будуємо два графіки поруч
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
fig.suptitle("Частотний розподіл розмірів файлів у файловій системі",
             fontsize=14, fontweight="bold")

# лівий стовпчикова діаграма по діапазонах
ax1 = axes[0]
ax1.bar(range(len(RANGES)), counts, color=COLORS, edgecolor="white", linewidth=0.6)
ax1.set_xticks(range(len(RANGES)))
ax1.set_xticklabels([r for _, _, r in RANGES], fontsize=9)
ax1.set_title("Кількість файлів за діапазоном")
ax1.set_ylabel("Кількість файлів")
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

# правий кумулятивний розподіл (CDF): показує яка частка файлів менша за X байт
ax2 = axes[1]
sorted_sizes = np.sort(sizes)
cdf = np.arange(1, len(sorted_sizes) + 1) / len(sorted_sizes)
ax2.plot(sorted_sizes, cdf, color="darkblue", linewidth=2.5)
ax2.set_xscale("log")
ax2.set_title("Кумулятивний розподіл розмірів файлів")
ax2.set_xlabel("Розмір файлу (байти, лог. шкала)")
ax2.set_ylabel("Частка файлів (%)")
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("file_size_analysis.png", dpi=200, bbox_inches="tight")
plt.show()