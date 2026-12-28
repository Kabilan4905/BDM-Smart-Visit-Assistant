import pandas as pd

visits = pd.read_csv("data/visit-log.csv")
outlets = pd.read_csv("data/outlets.csv")

visits["Visit Date"] = pd.to_datetime(
    visits["Visit Date"],
    dayfirst=True,
    errors="coerce"
)

latest_visit_date = visits["Visit Date"].max()

print("Latest visit date:", latest_visit_date)

last_visit = (
    visits.groupby("Outlet Code")["Visit Date"]
    .max()
    .reset_index()
)

last_visit["Days Since Visit"] = (
    latest_visit_date - last_visit["Visit Date"]
).dt.days

result = outlets.merge(
    last_visit,
    on="Outlet Code",
    how="left"
)

print("\nVisit recency distribution:")

print(
    result["Days Since Visit"]
    .describe()
)

print("\nOutlets not visited in 30+ days:",
      (result["Days Since Visit"] > 30).sum())

print("Outlets not visited in 60+ days:",
      (result["Days Since Visit"] > 60).sum())

print("\nTop 15 outlets with oldest visits:")

print(
    result.sort_values(
        "Days Since Visit",
        ascending=False
    )[
        ["Outlet Code", "Outlet Name", "Type",
         "Town", "Days Since Visit"]
    ].head(15).to_string(index=False)
)