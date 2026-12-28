import pandas as pd

# Load datasets
outlets = pd.read_csv("data/outlets.csv")
billing = pd.read_csv("data/billing-monthly.csv")
visits = pd.read_csv("data/visit-log.csv")
bdms = pd.read_csv("data/bdms.csv")


# 1. Outlet distribution by town

print("\n========== OUTLET DISTRIBUTION ==========")

print(outlets["Town"].value_counts().head(15))


# 2. Outlet distribution by type

print("\n========== OUTLET TYPES ==========")

print(outlets["Type"].value_counts())


# 3. Active vs inactive outlets

print("\n========== OUTLET STATUS ==========")

print(
    outlets["Status"]
    .fillna("Unknown")
    .str.strip()
    .str.upper()
    .value_counts()
)


# 4. Monthly billing summary

print("\n========== MONTHLY BILLING ==========")

billing["Month"] = pd.to_datetime(
    billing["Month"],
    format="%Y-%m",
    errors="coerce"
)

monthly = billing.groupby("Month").agg(
    Total_Units=("Units", "sum"),
    Total_Value=("Value", "sum"),
    Active_Outlets=("Outlet Code", "nunique")
)

print(monthly)


# 5. BDM visit distribution

print("\n========== BDM VISITS ==========")

print(visits["BDM Name"].value_counts())


# 6. Visit purpose distribution

print("\n========== VISIT PURPOSE ==========")

print(
    visits["Purpose"]
    .fillna("Not Recorded")
    .value_counts()
)


# 7. Visit duration analysis

print("\n========== VISIT DURATION ==========")

print(visits["Duration (mins)"].describe())


# 8. Outlet billing activity

print("\n========== OUTLET BILLING ACTIVITY ==========")

billing_count = billing.groupby("Outlet Code").agg(
    Billing_Months=("Month", "nunique"),
    Total_Billing=("Value", "sum"),
    Total_Units=("Units", "sum")
)

print(billing_count.describe())


# 9. Check relationship between datasets

print("\n========== DATA RELATIONSHIPS ==========")

print(
    "Outlets without billing records:",
    len(set(outlets["Outlet Code"]) - set(billing["Outlet Code"]))
)

print(
    "Outlets without visit records:",
    len(set(outlets["Outlet Code"]) - set(visits["Outlet Code"]))
)

print(
    "Visits with unknown outlet codes:",
    len(set(visits["Outlet Code"]) - set(outlets["Outlet Code"]))
)

print(
    "Visits with unknown BDM codes:",
    len(set(visits["BDM Code"]) - set(bdms["BDM Code"]))
)