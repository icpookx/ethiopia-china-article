"""Контроль качества датасета. Пишет docs/qc_report.md.
Запуск: python3 qc.py <папка комплекта> <исходный xlsx AidData>
"""
import sys, os, random
import pandas as pd
import openpyxl

root, xlsx = sys.argv[1], sys.argv[2]
D = os.path.join(root, "data")
ds = pd.read_csv(os.path.join(D, "dataset.csv"), keep_default_na=False)
dic = pd.read_csv(os.path.join(D, "dictionary.csv"), keep_default_na=False)
cb = pd.read_csv(os.path.join(D, "codebook.csv"), keep_default_na=False)
rel = pd.read_csv(os.path.join(D, "relations.csv"), keep_default_na=False)
per = pd.read_csv(os.path.join(D, "periods.csv"), keep_default_na=False)
tl = pd.read_csv(os.path.join(D, "timeline.csv"), keep_default_na=False)
num = lambda s: pd.to_numeric(s, errors="coerce")
out, fails, checks = [], [], []

def check(name, ok, detail=""):
    checks.append(f"| {name} | {'да' if ok else 'НЕТ'} | {detail} |")
    if not ok: fails.append(name)

out += ["# Отчёт о контроле качества", "", f"Датасет: data/dataset.csv, строк: {len(ds)}, колонок: {ds.shape[1]}.", "",
        "@@CHECKS@@"]
check("project_id уникален", ds.project_id.is_unique)
check("aiddata_id уникален", ds.aiddata_id.is_unique)
key = ["title", "year", "creditor", "amount_usd2023"]
dups = ds[ds.duplicated(key, keep=False)]
check("нет дублей по (название, год, кредитор, сумма)", len(dups) == 0, f"найдено {len(dups)}")
check("year в пределах 2000–2023", ds.year.between(2000, 2023).all(), f"{ds.year.min()}–{ds.year.max()}")
check("год даты совпадает с year", (ds.commitment_date.str[:4].astype(int) == ds.year).all())
a, n = num(ds.amount_usd2023), num(ds.amount_nominal_usd)
check("суммы положительные", (a.dropna() > 0).all() and (n.dropna() > 0).all(), f"мин. {a.min():,.0f}, макс. {a.max():,.0f} долл. 2023 г.")
check("сумма 2023 г. и номинал заданы вместе", (a.isna() == n.isna()).all())
check("нет пустых ячеек (пропуск только как NA)", not (ds.astype(str) == "").any().any())
check("кодбук описывает все колонки и только их", list(cb.variable) == list(ds.columns), f"{len(cb)} переменных")
for var in dic.variable.unique():
    if var not in ds.columns: continue
    bad = set(ds[var].unique()) - set(dic[dic.variable == var].code)
    check(f"значения {var} только из словаря", not bad, ", ".join(map(str, bad)))
check("связи: каждый from_project_id есть в датасете", rel.from_project_id.isin(ds.project_id).all(), f"{len(rel)} связей")
check("связи: каждый to_project_id есть в датасете", rel.to_project_id.isin(ds.project_id).all())
check("связи: реструктуризация указывает на заём",
      ds.set_index("project_id").loc[rel.to_project_id, "flow_type"].isin(["Loan", "Debt rescheduling"]).all())
check("period_id датасета есть в periods.csv", ds.period_id.isin(per.period_id).all())
check("period_id хронологии есть в periods.csv", tl.period_id.isin(per.period_id).all())
check("каждая запись отнесена к форме или помечена unclear", ds.form.ne("").all(), f"unclear: {(ds.form == 'unclear').sum()}")

out += ["", "## 2. Пропуски по полям", "", "| Поле | NA | Доля | Что значит NA |", "|---|---|---|---|"]
for _, r in cb.iterrows():
    k = (ds[r.variable] == "NA").sum()
    if k: out.append(f"| {r.variable} | {k} | {k/len(ds):.0%} | {r.missing.split(' (')[0]} |")
out.append("")
out.append("Нулей вместо пропусков нет: сумма 0 в датасете не встречается.")
out.append("")
check("в суммах нет нулей", not (a == 0).any())

# ---------- 3. Повторное извлечение 10% строк ----------
random.seed(2026)
sample = sorted(random.sample(list(ds.aiddata_id), k=round(len(ds) * 0.1)))
wb = openpyxl.load_workbook(xlsx, read_only=True)
ws = wb["CLG-Global 1.0_Records"]
it = ws.iter_rows(values_only=True)
head = list(next(it))
ix = {c: head.index(c) for c in ["AidData_Record_ID", "Commitment_Year", "Amount_Constant_USD_2023", "Funding_Agencies", "Flow_Type", "Sector_Name", "Status", "Country_of_Activity"]}
raw = {}
for row in it:
    if row[ix["AidData_Record_ID"]] in sample:
        raw[row[ix["AidData_Record_ID"]]] = row
mism = []
for aid in sample:
    r, d = raw[aid], ds[ds.aiddata_id == aid].iloc[0]
    ra = r[ix["Amount_Constant_USD_2023"]]
    pairs = [("страна", r[ix["Country_of_Activity"]], "Ethiopia"), ("year", int(r[ix["Commitment_Year"]]), d.year),
             ("creditor", str(r[ix["Funding_Agencies"]]).strip(), d.creditor), ("flow_type", r[ix["Flow_Type"]], d.flow_type),
             ("sector_name", r[ix["Sector_Name"]], d.sector_name), ("status", r[ix["Status"]], d.status),
             ("amount", "NA" if ra in (None, "") else round(float(ra), 2), "NA" if d.amount_usd2023 == "NA" else round(float(d.amount_usd2023), 2))]
    for f, x, y in pairs:
        if str(x) != str(y) and not (f == "amount" and x != "NA" and y != "NA" and abs(float(x) - float(y)) < 0.01):
            mism.append(f"{d.project_id} {f}: {x} ≠ {y}")
out += ["", "## 3. Повторное извлечение 10% строк", "",
        f"Случайно выбраны {len(sample)} строк (seed 2026). Они заново прочитаны из исходного файла AidData другим способом "
        "(библиотека openpyxl, без pandas) и сравнены по 7 полям: страна, год, кредитор, вид потока, отрасль, статус, сумма.", "",
        f"Расхождений: {len(mism)}." + ("" if not mism else " " + "; ".join(mism)), "",
        "Выборка (project_id): " + ", ".join(ds.set_index("aiddata_id").loc[sample, "project_id"]), ""]
out.append("")
check("повторное извлечение 10% без расхождений", not mism)

# ---------- 4. Сверка с профилем AidData 2026 ----------
g = ds[ds.in_aggregates == "yes"].copy(); g["a"] = num(g.amount_usd2023)
loans = g[g.flow_type == "Loan"]
ex = loans[loans.creditor_group == "exim"]
prof = [
    ("Число проектов 2000–2023", "305", f"{len(g)}"),
    ("Сумма, млрд долл. 2023 г.", "18,9", f"{g.a.sum()/1e9:.2f}"),
    ("Доля займов в сумме", "94%", f"{loans.a.sum()/g.a.sum():.1%}"),
    ("Число займов", "86", f"{len(loans)}"),
    ("Число грантов (вкл. списания долга)", "196", f"{g.form.isin(['grant','debt_relief']).sum()}"),
    ("Транспорт + энергетика + связь", "78%", f"{g[g.sector_group=='hardware'].a.sum()/g.a.sum():.1%}"),
    ("Займы Эксимбанка: число / сумма", "57 / 10,9 млрд", f"{len(ex)} / {ex.a.sum()/1e9:.2f} млрд"),
    ("Займы Эксимбанка в 2013 г.", "4,4 млрд, 10 займов", f"{ex[ex.year==2013].a.sum()/1e9:.2f} млрд, {(ex.year==2013).sum()} займов"),
    ("Новые обязательства 2019–2023 гг.", "261 млн", f"{g[g.year>=2019].a.sum()/1e6:.0f} млн"),
    ("Займы после 2017 г.", "2 займа в 2018 г.", f"{len(loans[loans.year>=2018])} (годы: {', '.join(map(str, sorted(int(y) for y in loans[loans.year>=2018].year.unique())))})"),
]
out += ["## 4. Сверка итогов с профилем AidData (май 2026)", "",
        "Профиль — отдельный документ AidData по Эфиопии. Он сделан на той же базе, поэтому проверяет нашу выгрузку, а не саму базу.", "",
        "| Показатель | Профиль | Наш датасет |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a, b, c in prof] + [""]

# ---------- 5. Сверка строк с независимым источником ----------
mofed = [(70086, 1289.03, "ж/д Себета – Адама – Мэйсо"), (70085, 981.26, "ж/д Мэйсо – Дэвэле"), (70083, 220.47, "подвижной состав ж/д"),
         (30244, 1002.97, "ЛЭП ГЭС «Возрождение» 500 кВ"), (34447, 470.00, "ГЭС Гибе III (ICBC)"), (105839, 460.07, "Гибе III, генераторы (ICBC)"),
         (30555, 199.58, "Гибе III, ЛЭП (Эксимбанк)"), (105831, 88.51, "Гибе III, подстанция"), (59363, 99.55, "Гибе III – Аддис-Абеба, ЛЭП"),
         (59365, 88.41, "Гибе III – Аддис-Абеба, подстанция"), (52938, 249.32, "ЛЭП Генале Дава III – Хавасса"), (80, 7.50, "дорога Готера – Волло Сэфэр (грант)")]
out += ["## 5. Сверка строк с независимым источником", "",
        "Источник: таблицы Министерства финансов Эфиопии (MOFED 2023), опубликованные в статье «Infrastructure Development in Ethiopia and Its Impact on Economic Diplomacy With China» "
        "(Journal of Management and Strategy, 2024, vol. 15, no. 1, табл. 3, 4, 6). Суммы там в номинальных долларах, поэтому сравниваем с amount_nominal_usd.", "",
        "| project_id | Проект | MOFED, млн | AidData, млн | Совпадает |", "|---|---|---|---|---|"]
ok_rows = 0
for aid, m, name in mofed:
    d = ds[ds.aiddata_id == aid].iloc[0]
    v = float(d.amount_nominal_usd) / 1e6
    ok = abs(v - m) < 0.01
    ok_rows += ok
    out.append(f"| {d.project_id} | {name} | {m:.2f} | {v:.2f} | {'да' if ok else 'нет'} |")
out += ["", f"Совпало {ok_rows} из {len(mofed)}.", "",
        "Расхождения с литературой (не ошибки ввода, а разные данные источников):", "",
        "- ET0008, заём на текстильную фабрику в Авасе (2001): AidData 3,4 млн долл.; Бротигам и Тан (2012) пишут «от 1 до 2,3 млн». Сумма спорная.",
        "- ET0081, заём ICBC на ГЭС Гибе III (2010): AidData и MOFED 470 млн; Ж.-П. Кабестан (2012) 500 млн; у Бротигам и Тан 85% от 495 млн (около 420 млн). Берём 470 млн как цифру эфиопского Минфина.",
        "- Заём 1971 г. (в датасет не входит): С. Адем — 200 млн юаней; Байе и Хуссен (2025) — 210 млн долл. В хронологии указана цифра Адема со сноской.", ""]
check("сверка с MOFED: все строки совпали", ok_rows == len(mofed), f"{ok_rows}/{len(mofed)}")

i = out.index("@@CHECKS@@")
out[i:i+1] = ["## 1. Проверки", "", "| Проверка | Пройдена | Подробности |", "|---|---|---|"] + checks + [""]
m = ds[ds.project_id == "ET0347"].iloc[0]
out += ["## 6. Сверка трёх записей с первоисточниками и СМИ", "",
        "10.11.2026 автор открыл в браузере первые ссылки (source_url) трёх записей. Открылась одна из трёх, поэтому остальное проверено по СМИ и по данным Минфина Эфиопии.", "",
        "| project_id | Что проверено | Источник | Результат |", "|---|---|---|---|",
        f"| ET0347 | дата, проект, стороны | сайт посольства КНР в Эфиопии, сообщение от 15.02.2023 (source_url) | совпало: обмен нотами 14.02.2023 (в датасете {m.commitment_date}), запчасти для лёгкого метро Аддис-Абебы, посол Чжао Чжиюань и министр финансов Ахмед Шиде; суммы на странице нет |",
        "| ET0347 | сумма | Ethiopian News Agency, 15.02.2023; South China Morning Post, 17.02.2023 | совпало: ENA даёт 1,22 млрд быр, SCMP — 155 млн юаней (в AidData 155 млн юаней). Мелкое расхождение между СМИ: 573 вида запчастей у ENA, 579 у Ethiopian Monitor |",
        "| ET0199, ET0208 | суммы и подрядчик | Xinhua Silk Road (слова посла Тань Цзяня при запуске проекта в Мэкэле) | близко: посол назвал беспроцентный заём 80 млн долл. и льготный заём 150 млн долл.; в AidData 81,6 и 161,8 млн долл. (540 млн и 1,07 млрд юаней). Подрядчик China Gezhouba совпал |",
        "| ET0199 | сумма | The Reporter Ethiopia (по ENA) | расходится: 250 млн долл. от Эксимбанка из 270 млн стоимости. Скорее всего, это вся китайская часть, а не один заём |",
        "| ET0199, ET0208 | дата | страница записи на china.aiddata.org; слова посла | рамочное соглашение подписано 10.05.2018, а в поле даты AidData стоит 13.06.2018. Год один, на ряды по годам не влияет |",
        "| ET0210 | сумма и подрядчик | таблица MOFED 2023 (Journal of Management and Strategy, 2024, табл. 4) | совпало: грант 57,00 млн долл., подрядчик Sinohydro. В названии записи AidData стоит 56 млн — неточность самой базы; в поле суммы 57 млн |",
        "", "Страницы et.mofcom.gov.cn для ET0199 и ET0210 не открылись. Вывод: даты, проекты и подрядчики подтверждаются; суммы подтверждаются точно там, где есть официальный документ, и приблизительно там, где источник — устные заявления и СМИ.", ""]
check("ET0347: дата в датасете совпадает с первоисточником", m.commitment_date == "2023-02-14" and m.date_estimated == "no", m.commitment_date)
out.insert(4, f"**Итог: {'все проверки пройдены' if not fails else 'не пройдены: ' + ', '.join(fails)}.**\n")
open(os.path.join(root, "docs", "qc_report.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
