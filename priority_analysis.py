import pandas as pd

outlets = pd.read_csv("data/outlets.csv")
billing = pd.read_csv("data/billing-monthly.csv")

# Convert month into datetime
billing["Month"] = pd.to_datetime(billing["Month"])

# Latest month in dataset
latest_month = billing["Month"].max()

previous_month = latest_month - pd.DateOffset(months=1)

# Pivot billing data
pivot = billing.pivot_table(
    index="Outlet Code",
    columns="Month",
    values="Value",
    aggfunc="sum",
    fill_value=0
)

# Calculate outlet activity
pivot["Latest Billing"] = pivot[latest_month]

pivot["Previous Billing"] = pivot[previous_month]

pivot["Total Billing"] = pivot.iloc[:, :-2].sum(axis=1)

# Categorize outlets
def classify(row):

    if row["Latest Billing"] == 0 and row["Total Billing"] > 0:
        return "Stopped Billing"

    elif row["Latest Billing"] > 0 and row["Previous Billing"] == 0:
        return "Recently Reactivated"

    elif row["Latest Billing"] > 0:
        return "Currently Billing"

    else:
        return "No Billing History"


pivot["Category"] = pivot.apply(classify, axis=1)

print("\n========== OUTLET CATEGORIES ==========")

print(pivot["Category"].value_counts())

# Merge outlet details
result = outlets.merge(
    pivot.reset_index(),
    on="Outlet Code",
    how="left"
)

print("\n========== HIGH PRIORITY OUTLETS ==========")

stopped = result[
    result["Category"] == "Stopped Billing"
]

print(
    stopped[
        ["Outlet Code", "Outlet Name", "Town",
         "Type", "Latest Billing", "Previous Billing"]
    ].head(20).to_string(index=False)
)

print("\n========== TOP BILLING OUTLETS ==========")

print(
    result.nlargest(10, "Total Billing")[
        ["Outlet Code", "Outlet Name", "Town", "Total Billing"]
    ].to_string(index=False)
)