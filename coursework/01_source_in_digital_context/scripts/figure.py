"""Рисунок 1: китайские обязательства перед Эфиопией по годам, 2000–2023.
Запуск: python3 figure.py <папка комплекта>
"""
import sys, os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

root = sys.argv[1]
ds = pd.read_csv(os.path.join(root, "data", "dataset.csv"), keep_default_na=False)
g = ds[ds.in_aggregates == "yes"].copy()
g["a"] = pd.to_numeric(g.amount_usd2023, errors="coerce") / 1e9
years = list(range(2000, 2024))
loans = g[g.form.str.startswith("loan")].groupby("year").a.sum().reindex(years, fill_value=0)
aid = g[g.form.isin(["grant", "debt_relief"])].groupby("year").a.sum().reindex(years, fill_value=0)
resc = g[g.form == "rescheduling"].groupby("year").size().reindex(years, fill_value=0)

SURF, INK, INK2, MUTED, GRID, BASE = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
BLUE, ORANGE = "#2a78d6", "#eb6834"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                     "axes.edgecolor": BASE, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})

fig = plt.figure(figsize=(11, 7.2), facecolor=SURF)
ax = fig.add_axes([0.07, 0.36, 0.9, 0.44], facecolor=SURF)
ax2 = fig.add_axes([0.07, 0.17, 0.9, 0.12], facecolor=SURF, sharex=ax)

w = 0.62
def bar(axx, x, bottom, h, color):
    if h <= 0: return
    axx.bar(x, h, w, bottom=bottom, color=color, edgecolor=SURF, linewidth=0.8, zorder=3)

for y in years:
    bar(ax, y, 0, loans[y], BLUE)
    bar(ax, y, loans[y], aid[y], ORANGE)

# этапы
bounds = [(1999.5, 2005.5, "P2  2000–2005"), (2005.5, 2012.5, "P3  2006–2012"),
          (2012.5, 2017.5, "P4  2013–2017"), (2017.5, 2023.5, "P5  2018–2023")]
for i, (a, b, lab) in enumerate(bounds):
    if i % 2 == 1:
        for axx in (ax, ax2):
            axx.axvspan(a, b, color="#f1f0ec", zorder=0, lw=0)
    ax.text((a + b) / 2, 8.15, lab, ha="center", va="bottom", fontsize=9.5, color=INK2, fontweight="bold")

ax.set_ylim(0, 8.1)
ax.set_xlim(1999.4, 2023.6)
ax.set_ylabel("млрд долл. США (цены 2023 г.)")
ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="x", labelbottom=False, length=0)
ax.tick_params(axis="y", length=0)

# подписи ключевых лет
notes = {2001: "списание долга\nи займы МОФКОМ", 2006: "кредит ZTE\n(связь)", 2010: "Гибе III,\nЛЭП",
         2013: "ж/д Аддис-Абеба – Джибути\nи ЛЭП ГЭС «Возрождение»", 2018: "«Пояс и путь»;\nпоследние 2 займа"}
for y, t in notes.items():
    top = loans[y] + aid[y]
    dx = 14 if y == 2018 else 0
    ax.annotate(f"{top:.2f}".replace(".", ",") + "\n" + t, (y, top), xytext=(dx, 6), textcoords="offset points",
                ha="center", va="bottom", fontsize=8.3, color=INK2, linespacing=1.15)

# легенда
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=ORANGE)],
          labels=["займы (беспроцентные, льготные, коммерческие)", "безвозмездная помощь и списание долга"],
          loc="upper right", bbox_to_anchor=(1.0, 0.88), frameon=False, fontsize=9)

# нижняя панель: реструктуризации
for y in years:
    if resc[y]:
        ax2.bar(y, resc[y], w, color=INK2, edgecolor=SURF, linewidth=1.5, zorder=3)
        ax2.text(y, resc[y] + 0.3, str(resc[y]), ha="center", va="bottom", fontsize=8.5, color=INK2)
ax2.set_ylim(0, 17)
ax2.set_yticks([])
for s in ("top", "right", "left"):
    ax2.spines[s].set_visible(False)
ax2.set_xticks(years)
ax2.set_xticklabels([str(y) if y % 2 == 0 or y in (2013,) else "" for y in years])
ax2.tick_params(axis="x", length=0)
ax2.text(1999.6, 14, "Реструктуризации долга, число записей (сумм в базе нет)", fontsize=9, color=INK2, va="bottom")

fig.text(0.07, 0.955, "Китайские обязательства перед Эфиопией по годам, 2000–2023 гг.", fontsize=14, fontweight="bold")
fig.text(0.07, 0.885, "305 записей AidData, всего 18,9 млрд долл. 2023 г. Почти всё пришлось\nна 2006–2017 гг. После 2018 г. новых займов почти нет, вместо них идут отсрочки долга.",
         fontsize=9.8, color=INK2)
fig.text(0.07, 0.045,
         "Источник: AidData. China’s Global Loans and Grants Dataset 1.0 (2025), записи с Recommended_for_Aggregates = Yes; расчёт автора (data/dataset.csv).\n"
         "Ограничения: 35% записей без суммы (в основном помощь натурой и реструктуризации), поэтому оранжевые столбики занижены. "
         "Это обязательства в год подписания,\nа не реальные выплаты. Частных инвестиций и данных до 2000 г. и после 2023 г. нет. "
         "Пик 2013 г. держится на нескольких крупных займах (6,63 млрд, 35% всей суммы).",
         fontsize=8, color=MUTED, linespacing=1.4)
out = os.path.join(root, "viz", "figure_01.png")
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out, dpi=200, facecolor=SURF)
print(out, {y: round(loans[y] + aid[y], 2) for y in years})
