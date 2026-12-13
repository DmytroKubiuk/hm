import html, math, random, string
import matplotlib.pyplot as plt
from Crypto.Hash import RIPEMD160

NAME = "Куб'юк Дмитро Юрійович"
RUNS = 100
T_CRIT = 1.9842

FIRST = ["Олександр", "Максим", "Дмитро", "Артем", "Іван", "Андрій", "Богдан", "Тарас", "Назар", "Денис"]
MID = ["Олександрович", "Максимович", "Дмитрович", "Артемович", "Іванович", "Андрійович", "Богданович", "Тарасович"]
LAST = ["Шевченко", "Бондаренко", "Коваленко", "Бойко", "Ткаченко", "Кравченко", "Олійник", "Мельник", "Савченко", "Руденко"]
ALPHABET = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюяАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ" + string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{};:,.?/"

r160 = lambda s: RIPEMD160.new(data=s.encode()).hexdigest()
rand_pib = lambda: f"{random.choice(LAST)} {random.choice(FIRST)} {random.choice(MID)}"
fmt_num = lambda x: f"{x:.2f}"


def mutate(msg: str) -> str:
    chars = list(msg)
    for i in random.sample(range(len(chars)), min(random.randint(4, 8), len(chars))):
        chars[i] = random.choice(ALPHABET)
    return "".join(chars)


def preimage_steps(msg: str, mode: int) -> int:
    target, step = r160(msg)[-4:], 0
    while True:
        step += 1
        cand = f"{msg}{step}" if mode == 1 else mutate(msg)
        if cand != msg and r160(cand)[-4:] == target:
            return step


def birthday_steps(msg: str, mode: int) -> int:
    seen, step = set(), 0
    while True:
        step += 1
        cand = f"{msg}{step}" if mode == 1 else mutate(msg)
        if cand == msg:
            step -= 1
            continue
        tail = r160(cand)[-8:]
        if tail in seen:
            return step
        seen.add(tail)


def calc_stats(data):
    n = len(data)
    mean = sum(data) / n
    var = sum((x - mean) ** 2 for x in data) / (n - 1)
    sd = math.sqrt(var)
    margin = T_CRIT * sd / math.sqrt(n)
    return mean, var, sd, mean - margin, mean + margin


pibs = [NAME] + [rand_pib() for _ in range(RUNS - 1)]

results = {
    "Прообраз (варіант 1)": [preimage_steps(p, 1) for p in pibs],
    "Прообраз (варіант 2)": [preimage_steps(p, 2) for p in pibs],
    "Дні народження (варіант 1)": [birthday_steps(f"Студент: {p}", 1) for p in pibs],
    "Дні народження (варіант 2)": [birthday_steps(f"Студент: {p}", 2) for p in pibs],
}

fig, axes = plt.subplots(2, 2, figsize=(11, 7))
theo = [65536.00, 65536.00, 82137.00, 82137.00]
xticks = [0, 50000, 100000, 150000, 200000, 250000]

for ax, (title, vals), t_val in zip(axes.flat, results.items(), theo):
    mean, *_ = calc_stats(vals)
    ax.hist(vals, bins=15, color="#4c8c64", edgecolor="black", alpha=0.85)
    ax.axvline(mean, color="#c00000", linestyle="--", linewidth=1.5, label=f"Емпіричне середнє: {mean:.2f}")
    ax.axvline(t_val, color="#1f4e78", linestyle=":", linewidth=1.5, label=f"Теоретичне середнє: {t_val:.2f}")
    ax.set_xticks(xticks)
    ax.set_title(title, fontsize=10, fontweight="bold")
    ax.set_xlabel("Кількість спроб")
    ax.set_ylabel("Кількість запусків")
    ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig("histograms.png", dpi=200)

stat_rows = []
for title, vals in results.items():
    mean, var, sd, lo, hi = calc_stats(vals)
    stat_rows.append(
        f"<tr><td>{html.escape(title)}</td><td>{fmt_num(mean)}</td><td>{fmt_num(var)}</td>"
        f"<td>{fmt_num(sd)}</td><td>[{fmt_num(lo)}; {fmt_num(hi)}]</td></tr>"
    )

cols = list(results.values())
run_rows = [
    f"<tr><td>{i + 1}</td><td>{cols[0][i]}</td><td>{cols[1][i]}</td><td>{cols[2][i]}</td><td>{cols[3][i]}</td></tr>"
    for i in range(RUNS)
]

doc = f"""<!doctype html><meta charset="utf-8">
<h3>Зведені статистичні оцінки (100 запусків)</h3>
<table>
<tr><th>Атака та варіант</th><th>Середнє</th><th>Дисперсія</th><th>Ст. відхилення</th><th>95% довірчий інтервал</th></tr>
{''.join(stat_rows)}
</table>
<h3>Кількість згенерованих повідомлень по запусках (№1–100)</h3>
<table>
<tr><th>Запуск №</th><th>Прообраз (вар. 1)</th><th>Прообраз (вар. 2)</th><th>Дні народж. (вар. 1)</th><th>Дні народж. (вар. 2)</th></tr>
{''.join(run_rows)}
</table>"""

open("stats_tables.html", "w", encoding="utf-8").write(doc)
print("ok")
