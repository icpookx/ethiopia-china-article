"""Таблицы этапов (M02, M03), сравнения (M01), словари и кодбук.
Запуск: python3 make_tables.py <папка комплекта>
"""
import sys, os
import pandas as pd

root = sys.argv[1]
D = os.path.join(root, "data")
ds = pd.read_csv(os.path.join(D, "dataset.csv"), keep_default_na=False)
agg = ds[ds.in_aggregates == "yes"].copy()
agg["amt"] = pd.to_numeric(agg.amount_usd2023, errors="coerce")

def bn(x):
    return round(x / 1e9, 2)

# ---------- 1. Этапы (M03) ----------
periods = [
    ("P1", 1970, 1990,
     "безвозмездная помощь и беспроцентные займы правительства КНР под сельские проекты и дороги",
     "1970 г.: дипотношения; 1971 г.: заём 200 млн юаней (визит Хайле Селассие)",
     "Adem 2012; Brautigam, Tang 2012; Bayeh, Hussen 2025",
     "Рядов данных нет; при Дерге (1974–1991) помощь сокращалась, но не прекращалась. Граница 1991 г. политическая, а не экономическая."),
    ("P2", 1991, 2005,
     "малые беспроцентные займы и гранты МОФКОМ; списание старого долга",
     "2001 г.: два беспроцентных займа МОФКОМ и списание долга по займам 1971–1990 гг.",
     "AidData CLG-Global 1.0; Brautigam, Tang 2012",
     "AidData начинается с 2000 г., поэтому 1991–1999 гг. в датасете нет."),
    ("P3", 2006, 2012,
     "крупные экспортные кредиты госбанков (CDB, Эксимбанк) под связь и энергетику",
     "2006 г.: кредит ZTE на деньги CDB на 1,53 млрд долл.; саммит ФОКАК в Пекине",
     "AidData CLG-Global 1.0; Cabestan 2012",
     "По форме не отличается от P4; отличие в масштабе и в главной отрасли (связь и энергетика, а не транспорт)."),
    ("P4", 2013, 2017,
     "крупные займы Эксимбанка под транспорт и энергетику (пик)",
     "2013 г.: займы на железную дорогу Аддис-Абеба – Джибути и ЛЭП ГЭС «Возрождение»",
     "AidData CLG-Global 1.0; MOFED 2023 (по: Infrastructure Development…, 2024)",
     "Пик держится на одном 2013 г. (6,63 млрд, 35% всей суммы 2000–2023 гг.). Без 2013 г. P4 близок к P3."),
    ("P5", 2018, 2025,
     "реструктуризация долга; новые займы почти прекращены",
     "2018 г.: меморандум о «Поясе и пути» и последние 2 займа (Мэкэле); 2019–2024 гг.: отсрочки и реструктуризации",
     "AidData CLG-Global 1.0; профиль AidData 2026",
     "По сумме ведущая форма здесь гранты (больше всего здравоохранение, в том числе помощь против COVID-19, и сельское хозяйство), а суммы реструктуризаций в базе не указаны. Но 21 реструктуризация затронула 62 займа на 15,84 млрд долл. 2023 г. (84% всех обязательств 2000–2023 гг.). 2024–2025 гг. в AidData нет."),
]
rows = []
for pid, a, b, form, event, src, disputed in periods:
    x = agg[agg.period_id == pid]
    if len(x):
        loans_new = int(x.form.str.startswith("loan").sum())
        resc = int((x.form == "rescheduling").sum())
        total = x.amt.sum()
        lead = x.groupby("form").amt.sum().idxmax()
        lead_share = round(x.groupby("form").amt.sum().max() / total * 100, 1)
        n, s = len(x), bn(total)
    else:
        loans_new = resc = n = "NA"; s = lead = lead_share = "NA"
    rows.append({"period_id": pid, "start": a, "end": b,
                 "criterion": "ведущая форма китайского присутствия (главный финансовый инструмент периода)",
                 "leading_form": form, "key_event": event,
                 "aiddata_records": n, "aiddata_sum_bn_usd2023": s,
                 "aiddata_top_form_by_sum": lead, "aiddata_top_form_share_pct": lead_share,
                 "new_loans": loans_new, "reschedulings": resc,
                 "disputed_cases": disputed, "source": src})
pd.DataFrame(rows).to_csv(os.path.join(D, "periods.csv"), index=False, encoding="utf-8")

# ---------- 2. Хронология (M02) ----------
tl = [
    ("1970-11-24", "P1", "КНР и Эфиопия устанавливают дипломатические отношения", "внешняя политика: признание КНР Эфиопией", "Совместное коммюнике 1970 г. (МИД КНР)"),
    ("1971-10", "P1", "Визит Хайле Селассие в Пекин; беспроцентный заём 200 млн юаней", "борьба КНР за признание в ООН; поиск Эфиопией партнёров кроме США", "Adem 2012 (в Bayeh, Hussen 2025 сумма дана как 210 млн долл.)"),
    ("1975/1982", "P1", "Строительство дороги Ворета – Велдия (293 км) на беспроцентный заём", "помощь развитию сельских районов", "Brautigam, Tang 2012 (по Bartke 1989)"),
    ("1977", "P1", "Охлаждение отношений: Дерг опирается на СССР", "холодная война, советско-китайский раскол", "Bayeh, Hussen 2025"),
    ("1988", "P1", "Визит Менгисту в Пекин; беспроцентный заём более 10 млн долл.", "ослабление советской помощи Дергу", "Bayeh, Hussen 2025"),
    ("1991-05", "P2", "Падение Дерга; к власти приходит РДФЭН", "смена режима в Эфиопии", "общеизвестный факт"),
    ("2001", "P2", "Два беспроцентных займа МОФКОМ (дорога и жильё в Аддис-Абебе, текстильная фабрика в Авасе); списание долга по займам 1971–1990 гг.", "курс КНР на «выход вовне», подготовка ФОКАК", "AidData CLG-Global 1.0, записи 589, 592, 33139"),
    ("2006", "P3", "Кредит поставщика от ZTE на деньги CDB на модернизацию связи (1,53 млрд долл.)", "господдержка экспорта китайских компаний", "AidData CLG-Global 1.0, запись 59129; Cabestan 2012"),
    ("2010", "P3", "ICBC и Эксимбанк финансируют ГЭС Гибе III после отказа Всемирного банка", "уход западных кредиторов из спорного проекта", "AidData, записи 34447, 30555; Cabestan 2012"),
    ("2013", "P4", "Займы Эксимбанка на железную дорогу Аддис-Абеба – Джибути (около 2,5 млрд долл.) и кредит на ЛЭП ГЭС «Возрождение» (1 млрд)", "план роста и преобразований Эфиопии; спрос на инфраструктуру", "AidData, записи 70083, 70085, 70086, 30244; MOFED 2023"),
    ("2018-09-03", "P5", "Меморандум о присоединении Эфиопии к «Поясу и пути»; последние новые займы (водоснабжение Мэкэле)", "формальное оформление уже существующей модели", "профиль AidData 2026; AidData, записи 60762, 66045"),
    ("2019", "P5", "ICBC приостанавливает выплаты по займу на сахарный завод Омо Кураз 5", "долговой кризис Эфиопии", "профиль AidData 2026"),
    ("2020/2021", "P5", "Отсрочка платежей Эксимбанку по инициативе G20 (DSSI)", "пандемия COVID-19, долговой кризис", "профиль AidData 2026"),
    ("2023-10", "P5", "Отношения повышены до «всепогодного стратегического партнёрства»", "политическое закрепление связей при отсутствии новых займов", "Совместное заявление 2023 г. (МИД КНР)"),
    ("2024-08", "P5", "План реструктуризации долга с Эксимбанком и CDB; долг на конец 2024 г. около 8,7 млрд долл.", "долговой кризис, Общая рамка G20", "профиль AidData 2026"),
    ("2025-05", "P5", "Сделки с китайскими компаниями на 1,7 млрд долл. в энергетике и добыче", "возможный переход к частным инвестициям", "профиль AidData 2026 (по Reuters)"),
]
pd.DataFrame(tl, columns=["date", "period_id", "event", "driving_force", "source"]).assign(
    event_id=[f"E{i+1:02d}" for i in range(len(tl))])[
    ["event_id", "date", "period_id", "event", "driving_force", "source"]].to_csv(
    os.path.join(D, "timeline.csv"), index=False, encoding="utf-8")

# ---------- 3. Сравнение этапов (M01) ----------
def feat(x):
    t = x.amt.sum()
    years = x.year.max() - x.year.min() + 1
    loans = x[x.form.str.startswith("loan")]
    infra = x[x.infrastructure == "yes"]
    infra_known = infra[infra.chinese_contractor != "NA"]
    return {
        "records": len(x),
        "sum_bn_usd2023": bn(t),
        "sum_per_year_bn": round(t / years / 1e9, 2),
        "loan_share_pct": round(loans.amt.sum() / t * 100, 1),
        "new_loans": len(loans),
        "hardware_share_pct": round(x[x.sector_group == "hardware"].amt.sum() / t * 100, 1),
        "exim_share_pct": round(x[x.creditor_group == "exim"].amt.sum() / t * 100, 1),
        "grants": int((x.form == "grant").sum()),
        "reschedulings": int((x.form == "rescheduling").sum()),
        "infra_chinese_contractor_pct": (round((infra_known.chinese_contractor == "yes").mean() * 100, 1) if len(infra_known) else "NA"),
        "amount_missing_pct": round(x.amt.isna().mean() * 100, 1),
    }
defs = {
    "records": "число записей AidData (in_aggregates = yes)",
    "sum_bn_usd2023": "сумма обязательств, млрд долл. 2023 г.",
    "sum_per_year_bn": "сумма, делённая на число лет периода в датасете",
    "loan_share_pct": "доля займов в сумме, %",
    "new_loans": "число новых займов",
    "hardware_share_pct": "доля транспорта, энергетики и связи в сумме, %",
    "exim_share_pct": "доля Эксимбанка в сумме, %",
    "grants": "число грантов, стипендий и техпомощи",
    "reschedulings": "число реструктуризаций долга",
    "infra_chinese_contractor_pct": "доля инфраструктурных проектов с китайским подрядчиком (из тех, где подрядчик указан), %",
    "amount_missing_pct": "доля записей без суммы, %",
}
cases = {"P2": "2000–2005", "P3": "2006–2012", "P4": "2013–2017", "P5": "2018–2023"}
f = {pid: feat(agg[agg.period_id == pid]) for pid in cases}
comp = pd.DataFrame([{"feature": k, "definition": v, **{f"{p} ({y})": f[p][k] for p, y in cases.items()}} for k, v in defs.items()])
comp.to_csv(os.path.join(D, "comparanda.csv"), index=False, encoding="utf-8")

# ---------- 4. Контролируемые словари ----------
dic = [
    ("in_aggregates", "yes", "запись входит в итоги AidData", "Recommended_for_Aggregates = Yes"),
    ("in_aggregates", "no", "запись не входит в итоги", "отменённые, обещания, рамочные соглашения"),
    ("exclusion_reason", "NA", "не применимо (запись входит в итоги)", ""),
    ("exclusion_reason", "cancelled", "проект отменён", "Status = Cancelled"),
    ("exclusion_reason", "pledge", "только обещание, без подписанного соглашения", "Status = Pipeline: Pledge"),
    ("exclusion_reason", "umbrella", "рамочное соглашение; деньги учтены в других записях", "Umbrella = Yes"),
    ("exclusion_reason", "other", "иная причина", "резерв, в данных не встречается"),
]
for pid, a, b, form, *_ in periods:
    dic.append(("period_id", pid, f"{a}–{b}: {form}", "по году обязательства (year)"))
for code, label, rule in [
    ("mofcom", "Министерство коммерции КНР (МОФКОМ)", "в названии кредитора есть Ministry of Commerce"),
    ("exim", "Эксимбанк КНР", "головная организация Export-Import Bank of China"),
    ("cdb", "Банк развития Китая", "головная организация China Development Bank"),
    ("comm_bank", "государственные коммерческие банки (ICBC, CCB и др.)", "головная организация - коммерческий банк"),
    ("soe", "государственные компании (ZTE, CRCC, CET и др.)", "все прочие кредиторы-компании"),
    ("gov_other", "другие госорганы КНР (посольство, Минобразования, неуказанный орган)", "PRC Central Government / Unspecified / Public University без МОФКОМ"),
    ("subnational", "власти провинций и городов КНР", "PRC Subnational Government"),
]:
    dic.append(("creditor_group", code, label, rule))
for code, label, rule in [
    ("grant", "безвозмездная помощь (грант, техпомощь, стипендии)", "Flow_Type = Grant / Free-standing technical assistance / Scholarships"),
    ("debt_relief", "списание долга", "Flow_Type = Debt forgiveness"),
    ("loan_interest_free", "беспроцентный заём", "Loan и Interest_Free_Loan = Yes"),
    ("loan_concessional", "льготный заём", "Loan и Flow_Class = ODA"),
    ("loan_commercial", "коммерческий или экспортный заём", "Loan и Flow_Class = OOF"),
    ("loan_unclear", "заём с неясными условиями", "Loan и Flow_Class = Vague"),
    ("rescheduling", "реструктуризация (отсрочка) долга", "Flow_Type = Debt rescheduling"),
    ("unclear", "тип не определён", "Flow_Type = Vague TBD; помечены как неопределимые"),
]:
    dic.append(("form", code, label, rule))
for code, label, rule in [
    ("hardware", "транспорт, энергетика, связь", "сектора OECD 210, 230, 220"),
    ("economy", "промышленность, сельское хозяйство, финансы, торговля", "сектора 320, 310, 240, 330"),
    ("social", "образование, здравоохранение, вода, госуправление, соцобъекты", "сектора 110, 120, 140, 150, 160"),
    ("humanitarian", "чрезвычайная и продовольственная помощь", "сектора 720, 520"),
    ("debt", "операции с долгом", "сектор 600"),
    ("other", "прочее и не указано", "сектора 410, 430, 998"),
]:
    dic.append(("sector_group", code, label, rule))
for var, vals in {
    "date_estimated": [("yes", "дата оценена AidData, надёжен только год", "Commitment_Date_Estimated = Yes"), ("no", "дата из документа", "")],
    "interest_free": [("yes", "беспроцентный", ""), ("no", "с процентом", ""), ("NA", "не применимо: запись не заём", "")],
    "infrastructure": [("yes", "строительство или ремонт объекта", "Infrastructure = Yes"), ("no", "не строительство", "поле AidData пусто")],
    "amount_estimated": [("yes", "сумма оценена AidData", ""), ("no", "сумма из документа", ""), ("NA", "суммы нет", "")],
    "chinese_contractor": [("yes", "среди исполнителей есть китайская организация", "в Implementing_Agencies_Type есть Chinese"),
                           ("no", "исполнители не китайские", ""), ("NA", "исполнитель не указан в AidData", "")],
    "financial_distress": [("yes", "есть признаки проблем с выплатой", "Financial_Distress = Yes"),
                           ("not_found", "признаков в AidData не найдено", "заём, поле пусто"),
                           ("NA", "не применимо: запись не заём", "")],
    "flow_class": [("ODA", "официальная помощь развитию", "по правилам ОЭСР"), ("OOF", "прочие официальные потоки (коммерческие условия)", ""),
                   ("Vague (ODA or OOF)", "неясно", "")],
}.items():
    for code, label, rule in vals:
        dic.append((var, code, label, rule))
for v in sorted(ds.status.unique()):
    dic.append(("status", v, {"Completion": "завершён", "Implementation": "реализуется", "Pipeline: Commitment": "соглашение подписано, работ ещё нет",
                              "Pipeline: Pledge": "только обещание", "Cancelled": "отменён"}[v], "словарь AidData"))
for v in sorted(ds.flow_type.unique()):
    dic.append(("flow_type", v, {"Grant": "грант", "Loan": "заём", "Free-standing technical assistance": "техническая помощь",
                                 "Debt rescheduling": "реструктуризация долга", "Scholarships/training in the donor country": "стипендии и обучение в Китае",
                                 "Vague TBD": "не определено", "Debt forgiveness": "списание долга"}[v], "словарь AidData"))
pd.DataFrame(dic, columns=["variable", "code", "label_ru", "rule"]).to_csv(os.path.join(D, "dictionary.csv"), index=False, encoding="utf-8")

# ---------- 5. Кодбук ----------
na = lambda col: f"{(ds[col] == 'NA').sum()} из {len(ds)}"
cb = [
    ("project_id", "строка", "ET0001–ET0358", "нет", "Уникальный ID записи в этом датасете; присвоен по возрастанию aiddata_id", "присваивается автором", "ET0124"),
    ("aiddata_id", "целое", "ID AidData", "нет", "Номер записи в AidData CLG-Global 1.0 (стабильный)", "AidData_Record_ID", "59129"),
    ("in_aggregates", "список", "yes; no", "нет", "Входит ли запись в итоговые суммы AidData", "Recommended_for_Aggregates", "yes"),
    ("exclusion_reason", "список", "NA; cancelled; pledge; umbrella", f"NA = не применимо ({na('exclusion_reason')})", "Почему запись не входит в итоги", "Status, Umbrella", "pledge"),
    ("year", "целое", "2000–2023", "нет", "Год подписания соглашения (обязательства)", "Commitment_Year", "2006"),
    ("commitment_date", "дата ISO 8601", "2000-01-01 – 2023-12-31", "нет", "Дата обязательства. Если date_estimated = yes, точный день неизвестен и дата условная (часто 1 января)", "Commitment_Date", "2006-10-06"),
    ("date_estimated", "список", "yes; no", "нет", "Оценила ли AidData дату сама (точный день в источниках не найден)", "Commitment_Date_Estimated", "no"),
    ("period_id", "список", "P2–P5 (P1 в данных нет)", "нет", "Этап периодизации по году (см. periods.csv)", "вычисляется из year", "P3"),
    ("title", "текст", "англ. название", "нет", "Название проекта в AidData (без перевода)", "Title", "ZTE provides $1.53 billion…"),
    ("creditor", "текст", "названия организаций через |", f"NA = не указан ({na('creditor')})", "Китайская организация, давшая деньги", "Funding_Agencies", "China Development Bank (CDB)"),
    ("creditor_group", "список", "см. dictionary.csv", "нет", "Группа кредитора", "Funding_Agencies_Parent + правило", "cdb"),
    ("recipient", "текст", "названия через |", f"NA = не указан в AidData ({na('recipient')})", "Эфиопская (или иная) организация-получатель", "Direct_Receiving_Agencies", "Ethiopian Telecommunications Corporation"),
    ("recipient_type", "список AidData", "словарь AidData", f"NA = не указан ({na('recipient_type')})", "Тип получателя", "Direct_Receiving_Agencies_Type", "Recipient State-owned Company"),
    ("flow_type", "список AidData", "см. dictionary.csv", "нет", "Вид передачи средств по AidData", "Flow_Type", "Loan"),
    ("form", "список", "см. dictionary.csv", "нет", "Форма присутствия (наша типология, M04)", "Flow_Type + Flow_Class + Interest_Free_Loan", "loan_commercial"),
    ("flow_class", "список", "ODA; OOF; Vague (ODA or OOF)", "нет", "Класс потока по правилам ОЭСР", "Flow_Class", "OOF"),
    ("interest_free", "список", "yes; no; NA", f"NA = не заём ({na('interest_free')})", "Беспроцентный ли заём", "Interest_Free_Loan", "no"),
    ("sector_code", "целое", "3-значный код OECD", "нет", "Отрасль по коду ОЭСР", "Sector_Code", "220"),
    ("sector_name", "список AidData", "названия секторов OECD", "нет", "Название отрасли", "Sector_Name", "COMMUNICATIONS"),
    ("sector_group", "список", "см. dictionary.csv", "нет", "Укрупнённая группа отраслей", "правило по sector_name", "hardware"),
    ("infrastructure", "список", "yes; no", "нет", "Строительство или ремонт физического объекта", "Infrastructure", "yes"),
    ("amount_usd2023", "число", "> 0, долл. США 2023 г.", f"NA = сумма не указана в источниках ({na('amount_usd2023')})", "Сумма обязательства в постоянных долларах 2023 г. (с учётом инфляции)", "Amount_Constant_USD_2023", "2872430967.14"),
    ("amount_nominal_usd", "число", "> 0, долл. США того года", f"NA = сумма не указана ({na('amount_nominal_usd')})", "Сумма в долларах года подписания (номинал)", "Amount_Nominal_USD", "1530725000.0"),
    ("amount_estimated", "список", "yes; no; NA", f"NA = суммы нет ({na('amount_estimated')})", "Оценила ли AidData сумму сама", "Amount_Estimated", "no"),
    ("status", "список AidData", "см. dictionary.csv", "нет", "Состояние проекта на октябрь 2025 г.", "Status", "Completion"),
    ("parent_group", "строка", "метка группы AidData", f"NA = запись не входит в группу ({na('parent_group')})", "Общая метка связанных записей (например, части одного проекта)", "Parent_ID", "594"),
    ("contractor", "текст", "названия через |", f"NA = не указан ({na('contractor')})", "Исполнители проекта (подрядчики, ведомства)", "Implementing_Agencies", "ZTE Corporation"),
    ("chinese_contractor", "список", "yes; no; NA", f"NA = исполнитель не указан ({na('chinese_contractor')})", "Есть ли среди исполнителей китайская организация", "Implementing_Agencies_Type", "yes"),
    ("financial_distress", "список", "yes; not_found; NA", f"NA = не заём ({na('financial_distress')})", "Признаки проблем с выплатой займа", "Financial_Distress", "yes"),
    ("source_count", "целое", "≥ 1", "нет", "Сколько источников подтверждает запись в AidData", "Total_Source_Count", "21"),
    ("official_source_count", "целое", "≥ 0", "нет", "Сколько из них официальных (документы правительств, банков)", "Official_Source_Count", "4"),
    ("source_url", "строка", "URL", f"NA = нет ссылки ({na('source_url')})", "Первая ссылка из списка источников AidData", "All_Source_URLs (первый элемент)", "http://www.ifpri.org/…"),
    ("source", "строка", "AidData CLG-Global 1.0, record N", "нет", "Провенанс строки: база и номер записи", "присваивается автором", "AidData CLG-Global 1.0, record 59129"),
]
assert [c[0] for c in cb] == list(ds.columns), "кодбук не совпадает с колонками датасета"
pd.DataFrame(cb, columns=["variable", "type", "allowed_values", "missing", "definition", "source_field", "example"]).to_csv(
    os.path.join(D, "codebook.csv"), index=False, encoding="utf-8")
print(pd.read_csv(os.path.join(D, "periods.csv")).iloc[:, [0, 6, 7, 8, 9, 10, 11]].to_string())
print(comp.to_string())
