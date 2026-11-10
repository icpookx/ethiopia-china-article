"""Сборка датасета bondarev_ethiopia из AidData CLG-Global 1.0.
Запуск: python3 build.py <путь к all.pkl или xlsx> <папка вывода>
"""
import sys, os, re
import pandas as pd

src, out = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(out, "data"), exist_ok=True)

if src.endswith(".pkl"):
    df = pd.read_pickle(src)
else:
    df = pd.read_excel(src, sheet_name="CLG-Global 1.0_Records")

e = df[df["Country_of_Activity"] == "Ethiopia"].copy()
e = e.sort_values("AidData_Record_ID").reset_index(drop=True)

def yn(v):
    return "yes" if str(v).strip() == "Yes" else "no"

def period(y):
    y = int(y)
    if y <= 1990: return "P1"
    if y <= 2005: return "P2"
    if y <= 2012: return "P3"
    if y <= 2017: return "P4"
    return "P5"

def creditor_group(parent, agencies):
    p, a = str(parent), str(agencies)
    if "Export-Import Bank" in p: return "exim"
    if "China Development Bank" in p: return "cdb"
    if "Ministry of Commerce" in a: return "mofcom"
    if any(k in p for k in ["Commercial Bank", "Construction Bank", "Bank of China"]): return "comm_bank"
    if "Subnational" in p: return "subnational"
    if p in ("PRC Central Government", "Unspecified PRC Public Sector Institution", "PRC Public University"):
        return "gov_other"
    return "soe"

def form(r):
    ft = r["Flow_Type"]
    if ft in ("Grant", "Free-standing technical assistance", "Scholarships/training in the donor country"):
        return "grant"
    if ft == "Debt forgiveness": return "debt_relief"
    if ft == "Debt rescheduling": return "rescheduling"
    if ft == "Loan":
        if str(r["Interest_Free_Loan"]) == "Yes": return "loan_interest_free"
        fc = r["Flow_Class"]
        if fc == "ODA": return "loan_concessional"
        if fc == "OOF": return "loan_commercial"
        return "loan_unclear"
    return "unclear"

SECTOR_GROUP = {
    "TRANSPORT AND STORAGE": "hardware", "ENERGY": "hardware", "COMMUNICATIONS": "hardware",
    "INDUSTRY, MINING, CONSTRUCTION": "economy", "AGRICULTURE, FORESTRY, FISHING": "economy",
    "BANKING AND FINANCIAL SERVICES": "economy", "TRADE POLICIES AND REGULATIONS": "economy",
    "EDUCATION": "social", "HEALTH": "social", "WATER SUPPLY AND SANITATION": "social",
    "OTHER SOCIAL INFRASTRUCTURE AND SERVICES": "social", "GOVERNMENT AND CIVIL SOCIETY": "social",
    "EMERGENCY RESPONSE": "humanitarian", "DEVELOPMENTAL FOOD AID/FOOD SECURITY ASSISTANCE": "humanitarian",
    "ACTION RELATING TO DEBT": "debt",
    "GENERAL ENVIRONMENTAL PROTECTION": "other", "OTHER MULTISECTOR": "other", "UNALLOCATED/UNSPECIFIED": "other",
}

def exclusion(r):
    if r["Recommended_for_Aggregates"] == "Yes": return "NA"
    if r["Status"] == "Cancelled": return "cancelled"
    if r["Status"] == "Pipeline: Pledge": return "pledge"
    if r["Umbrella"] == "Yes": return "umbrella"
    return "other"

def iso(d):
    if pd.isna(d): return "NA"
    try:
        return pd.to_datetime(str(d), format="%m/%d/%Y").strftime("%Y-%m-%d")
    except Exception:
        return pd.to_datetime(d).strftime("%Y-%m-%d")

def clean(v):
    if pd.isna(v) or str(v).strip() == "": return "NA"
    return re.sub(r"\s+", " ", str(v)).strip()

rows = []
for i, r in e.iterrows():
    amount = r["Amount_Constant_USD_2023"]
    impl_type = str(r["Implementing_Agencies_Type"])
    contractor = clean(r["Implementing_Agencies"])
    if contractor == "NA":
        ch = "NA"
    else:
        ch = "yes" if "Chinese" in impl_type else "no"
    is_loan = r["Flow_Type"] == "Loan"
    urls = clean(r["All_Source_URLs"])
    rows.append({
        "project_id": f"ET{i+1:04d}",
        "aiddata_id": int(r["AidData_Record_ID"]),
        "in_aggregates": yn(r["Recommended_for_Aggregates"]),
        "exclusion_reason": exclusion(r),
        "year": int(r["Commitment_Year"]),
        "commitment_date": iso(r["Commitment_Date"]),
        "date_estimated": yn(r["Commitment_Date_Estimated"]),
        "period_id": period(r["Commitment_Year"]),
        "title": clean(r["Title"]),
        "creditor": clean(r["Funding_Agencies"]),
        "creditor_group": creditor_group(r["Funding_Agencies_Parent"], r["Funding_Agencies"]),
        "recipient": clean(r["Direct_Receiving_Agencies"]),
        "recipient_type": clean(r["Direct_Receiving_Agencies_Type"]),
        "flow_type": clean(r["Flow_Type"]),
        "form": form(r),
        "flow_class": clean(r["Flow_Class"]),
        "interest_free": (yn(r["Interest_Free_Loan"]) if is_loan else "NA"),
        "sector_code": int(r["Sector_Code"]),
        "sector_name": clean(r["Sector_Name"]),
        "sector_group": SECTOR_GROUP[r["Sector_Name"]],
        "infrastructure": yn(r["Infrastructure"]),
        "amount_usd2023": ("NA" if pd.isna(amount) else round(float(amount), 2)),
        "amount_nominal_usd": ("NA" if pd.isna(r["Amount_Nominal_USD"]) else round(float(r["Amount_Nominal_USD"]), 2)),
        "amount_estimated": ("NA" if pd.isna(amount) else yn(r["Amount_Estimated"])),
        "status": clean(r["Status"]),
        "parent_group": clean(r["Parent_ID"]),
        "contractor": contractor,
        "chinese_contractor": ch,
        "financial_distress": (("yes" if str(r["Financial_Distress"]) == "Yes" else "not_found") if is_loan else "NA"),
        "source_count": int(r["Total_Source_Count"]),
        "official_source_count": int(r["Official_Source_Count"]),
        "source_url": urls.split("|")[0] if urls != "NA" else "NA",
        "source": f"AidData CLG-Global 1.0, record {int(r['AidData_Record_ID'])}",
    })

ds = pd.DataFrame(rows)
ds.to_csv(os.path.join(out, "data", "dataset.csv"), index=False, encoding="utf-8")

# Таблица связей: реструктуризация -> исходный заём
# (Parent_ID - метка группы, а не номер записи, поэтому он идёт полем parent_group в dataset.csv)
id2pid = dict(zip(ds.aiddata_id, ds.project_id))
rel = []
for _, r in e.iterrows():
    me = int(r["AidData_Record_ID"])
    for col, rtype in (("Rescheduled_Loan_Record_ID", "rescheduling_of"),):
        v = r[col]
        if pd.isna(v): continue
        for t in re.split(r"[|,;]", str(v)):
            t = t.strip()
            if not t: continue
            try: t = int(float(t))
            except ValueError: continue
            if t == me: continue
            rel.append({"from_project_id": id2pid[me], "from_aiddata_id": me, "relation_type": rtype,
                        "to_aiddata_id": t, "to_project_id": id2pid.get(t, "NA"),
                        "to_in_dataset": "yes" if t in id2pid else "no",
                        "source": f"AidData CLG-Global 1.0, field {col}"})
relations = pd.DataFrame(rel).drop_duplicates(subset=["from_aiddata_id", "relation_type", "to_aiddata_id"])
relations.insert(0, "relation_id", [f"R{i+1:04d}" for i in range(len(relations))])
relations.to_csv(os.path.join(out, "data", "relations.csv"), index=False, encoding="utf-8")
print(ds.shape, relations.shape)
print(relations.relation_type.value_counts(), relations.to_in_dataset.value_counts())
