import pandas as pd

visits = pd.read_csv("data/visit-log.csv")

bdm_outlet = (
    visits.groupby(["Outlet Code", "BDM Name"])
    .size()
    .reset_index(name="Visit Count")
)

# Find the highest visit count for each outlet
max_visits = (
    bdm_outlet.groupby("Outlet Code")["Visit Count"]
    .transform("max")
)

# Keep BDMs having the maximum visit count
top_visitors = bdm_outlet[
    bdm_outlet["Visit Count"] == max_visits
]

# Find outlets with multiple top BDMs
ties = top_visitors.groupby("Outlet Code").filter(
    lambda x: len(x) > 1
)

print("Number of outlets with tied BDM assignments:")
print(ties["Outlet Code"].nunique())

print("\nTied assignments:")
print(ties.to_string(index=False))