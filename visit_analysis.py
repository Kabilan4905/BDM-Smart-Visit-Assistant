import pandas as pd

outlets = pd.read_csv("data/outlets.csv")
visits = pd.read_csv("data/visit-log.csv")

visited = set(visits["Outlet Code"].dropna())
all_outlets = set(outlets["Outlet Code"].dropna())

never_visited = all_outlets - visited

print("Total outlets:", len(all_outlets))
print("Outlets with visit records:", len(visited))
print("Outlets without visit records:", len(never_visited))

print("\nOutlet types without visit records:")

result = outlets[outlets["Outlet Code"].isin(never_visited)]

print(result["Type"].value_counts())

print("\nSample outlets without visit records:")
print(
    result[["Outlet Code", "Outlet Name", "Type", "Town"]]
    .head(15)
    .to_string(index=False)
)