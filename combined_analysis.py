import pandas as pd

outlets = pd.read_csv("data/outlets.csv")
billing = pd.read_csv("data/billing-monthly.csv")
visits = pd.read_csv("data/visit-log.csv")

# Latest billing month
billing["Month"] = pd.to_datetime(billing["Month"])
latest_month = billing["Month"].max()

latest_billing = billing[
    billing["Month"] == latest_month
][["Outlet Code", "Value"]]

# Latest visit date
visits["Visit Date"] = pd.to_datetime(
    visits["Visit Date"],
    dayfirst=True,
    errors="coerce"
)

latest_visit_date = visits["Visit Date"].max()

last_visit = (
    visits.groupby("Outlet Code")["Visit Date"]
    .max()
    .reset_index()
)

last_visit["Days Since Visit"] = (
    latest_visit_date - last_visit["Visit Date"]
).dt.days

# Combine datasets
result = outlets.merge(
    latest_billing,
    on="Outlet Code",
    how="left"
)

result = result.merge(
    last_visit,
    on="Outlet Code",
    how="left"
)

result["Value"] = result["Value"].fillna(0)

# Find outlets with no July billing and no recent visit
priority = result[
    (result["Value"] == 0) &
    (result["Days Since Visit"] > 30)
]

print("Outlets with zero/no July billing and no visit in 30+ days:")
print(len(priority))

print("\nTop 20 outlets:")

print(
    priority.sort_values(
        "Days Since Visit",
        ascending=False
    )[
        ["Outlet Code", "Outlet Name", "Type",
         "Town", "Value", "Days Since Visit"]
    ].head(20).to_string(index=False)
)