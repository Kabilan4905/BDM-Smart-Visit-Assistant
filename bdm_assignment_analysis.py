import pandas as pd

visits = pd.read_csv("data/visit-log.csv")

# Count visits by each BDM for every outlet
bdm_outlet = (
    visits.groupby(["Outlet Code", "BDM Name"])
    .size()
    .reset_index(name="Visit Count")
)

# Number of different BDMs who visited each outlet
bdm_count = (
    bdm_outlet.groupby("Outlet Code")["BDM Name"]
    .nunique()
)

print("Outlet assignment analysis:")

print("\nOutlets visited by only one BDM:")
print((bdm_count == 1).sum())

print("\nOutlets visited by multiple BDMs:")
print((bdm_count > 1).sum())

print("\nMaximum BDMs visiting one outlet:")
print(bdm_count.max())

# Find outlets with the most visits from each BDM
main_bdm = (
    bdm_outlet.sort_values("Visit Count", ascending=False)
    .drop_duplicates("Outlet Code")
)

print("\nSample outlet-to-BDM mapping:")
print(main_bdm.head(20).to_string(index=False))