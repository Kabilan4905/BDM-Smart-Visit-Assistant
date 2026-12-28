import pandas as pd

billing = pd.read_csv("data/billing-monthly.csv")
billing["Month"] = pd.to_datetime(billing["Month"])

pivot = billing.pivot(
    index="Outlet Code",
    columns="Month",
    values="Value"
).fillna(0)

latest_month = pivot.columns.max()
previous_month = pivot.columns[-2]

reactivated = pivot[
    (pivot[latest_month] > 0) &
    (pivot[previous_month] == 0)
]

print("Recently reactivated outlets:")
print(reactivated[[previous_month, latest_month]].to_string())

print("\nCount:", len(reactivated))