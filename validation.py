import pandas as pd

outlets = pd.read_csv("data/outlets.csv")
billing = pd.read_csv("data/billing-monthly.csv")

# Latest month
billing["Month"] = pd.to_datetime(billing["Month"])

latest_month = billing["Month"].max()

print("Latest month:", latest_month)

latest_data = billing[billing["Month"] == latest_month]

print("\nUnique outlets billing in latest month:")
print(latest_data["Outlet Code"].nunique())

print("\nDuplicate outlet-month records:")
print(
    billing.duplicated(
        subset=["Outlet Code", "Month"]
    ).sum()
)

# Check outlets without billing history
no_billing = set(outlets["Outlet Code"]) - set(billing["Outlet Code"])

print("\nOutlets without billing history:", len(no_billing))

# Check latest month billing
print("\nLatest month billing summary:")
print(latest_data["Value"].describe())
print("\nOutlets with positive billing value:")
print(latest_data[latest_data["Value"] > 0]["Outlet Code"].nunique())

print("\nOutlets with zero billing value:")
print(latest_data[latest_data["Value"] == 0]["Outlet Code"].nunique())

print("\nZero-value billing records:")
print(latest_data[latest_data["Value"] == 0][
    ["Outlet Code", "Units", "Value"]
].to_string(index=False))