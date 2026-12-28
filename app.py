import streamlit as st
import pandas as pd
import sqlite3
import json
import time
from datetime import datetime
from zoneinfo import ZoneInfo
from google import genai
from math import radians, sin, cos, sqrt, atan2
from streamlit_geolocation import streamlit_geolocation

DB_PATH = "bdm_visits.db"


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="BDM Smart Visit Assistant",
    page_icon="📱",
    layout="wide"
)

st.title("📱 BDM Smart Visit Assistant")
st.write("Your daily assistant for managing outlet visits.")


# ==========================================
# 2. DATABASE INITIALIZATION
# ==========================================
def initialize_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS visit_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bdm_name TEXT,
            outlet_code TEXT,
            outlet_name TEXT,
            visit_time TEXT,
            checklist TEXT,
            payment REAL,
            order_taken TEXT,
            order_value REAL,
            issues TEXT,
            remarks TEXT,
            followup_date TEXT,
            latitude REAL,
            longitude REAL,
            distance REAL,
            location_status TEXT
        )
    """)

    # Add columns if an older version of the database is present.
    cursor.execute("PRAGMA table_info(visit_records)")
    existing_columns = {row[1] for row in cursor.fetchall()}

    required_columns = {
        "latitude": "REAL",
        "longitude": "REAL",
        "distance": "REAL",
        "location_status": "TEXT"
    }

    for column, data_type in required_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE visit_records ADD COLUMN {column} {data_type}"
            )

    conn.commit()
    conn.close()


initialize_database()


# ==========================================
# 3. LOAD DATASETS
# ==========================================
@st.cache_data
def load_data():
    outlets = pd.read_csv("data/outlets.csv")
    bdms = pd.read_csv("data/bdms.csv")
    billing = pd.read_csv("data/billing-monthly.csv")
    visits = pd.read_csv("data/visit-log.csv")

    billing["Month"] = pd.to_datetime(
        billing["Month"], errors="coerce"
    )

    visits["Visit Date"] = pd.to_datetime(
        visits["Visit Date"],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    for col in ["Latitude", "Longitude"]:
        outlets[col] = pd.to_numeric(outlets[col], errors="coerce")

    for col in ["Units", "Value"]:
        billing[col] = pd.to_numeric(billing[col], errors="coerce")

    return outlets, bdms, billing, visits


try:
    outlets, bdms, billing, visits = load_data()
except FileNotFoundError as error:
    st.error(
        "A required CSV file could not be found. Make sure the data folder "
        "contains outlets.csv, bdms.csv, billing-monthly.csv and visit-log.csv."
    )
    st.exception(error)
    st.stop()

st.success("All datasets loaded successfully!")


# ==========================================
# 4. DATASET OVERVIEW
# ==========================================
st.subheader("📊 Dataset Overview")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Outlets", len(outlets))
col2.metric("Total BDMs", len(bdms))
col3.metric("Billing Records", len(billing))
col4.metric("Historical Visit Records", len(visits))


# ==========================================
# 5. BDM SELECTION AND PROVISIONAL ASSIGNMENT
# ==========================================
st.divider()
st.subheader("👤 Select Your BDM Profile")

bdm_outlet = (
    visits.dropna(subset=["Outlet Code", "BDM Name"])
    .groupby(["Outlet Code", "BDM Name"])
    .size()
    .reset_index(name="Visit Count")
)

bdm_assignment = (
    bdm_outlet.sort_values(
        ["Visit Count", "BDM Name"],
        ascending=[False, True]
    )
    .drop_duplicates("Outlet Code")
)

assigned_outlets = outlets.merge(
    bdm_assignment[["Outlet Code", "BDM Name"]],
    on="Outlet Code",
    how="left"
)

bdm_names = sorted(bdms["Name"].dropna().unique().tolist())

if not bdm_names:
    st.error("No BDM names were found in bdms.csv.")
    st.stop()

selected_bdm = st.selectbox("Choose your name", bdm_names)

my_outlets = assigned_outlets[
    assigned_outlets["BDM Name"] == selected_bdm
].copy()

st.success(f"Welcome, {selected_bdm}!")

col1, col2 = st.columns(2)
col1.metric("Provisionally Assigned Outlets", len(my_outlets))
col2.metric("Outlet Types", my_outlets["Type"].nunique())


# ==========================================
# 6. BILLING ANALYSIS
# ==========================================
st.divider()
st.subheader("📈 Billing Analysis")

latest_month = billing["Month"].max()

if pd.notna(latest_month):
    latest_billing = (
        billing[billing["Month"] == latest_month]
        .groupby("Outlet Code", as_index=False)["Value"]
        .sum()
        .rename(columns={"Value": "Latest Billing"})
    )
    st.info(f"Latest billing month: {latest_month.strftime('%B %Y')}")
else:
    latest_billing = pd.DataFrame(columns=["Outlet Code", "Latest Billing"])
    st.warning("No valid billing month was found.")

my_outlets = my_outlets.merge(
    latest_billing,
    on="Outlet Code",
    how="left"
)


# ==========================================
# 7. HISTORICAL VISIT ANALYSIS
# ==========================================
last_visit = (
    visits.dropna(subset=["Visit Date"])
    .groupby("Outlet Code")["Visit Date"]
    .max()
    .reset_index()
    .rename(columns={"Visit Date": "Last Visit"})
)

my_outlets = my_outlets.merge(
    last_visit,
    on="Outlet Code",
    how="left"
)

reference_date = visits["Visit Date"].max()

if pd.notna(reference_date):
    my_outlets["Days Since Visit"] = (
        reference_date - my_outlets["Last Visit"]
    ).dt.days
else:
    my_outlets["Days Since Visit"] = pd.NA


# ==========================================
# 8. PRIORITY CALCULATION
# ==========================================
def get_priority(row):
    if pd.isna(row["Last Visit"]):
        return "High"

    if pd.isna(row["Latest Billing"]):
        if pd.notna(row["Days Since Visit"]) and row["Days Since Visit"] >= 30:
            return "High"
        return "Medium"

    if row["Latest Billing"] == 0:
        return "High"

    if pd.notna(row["Days Since Visit"]) and row["Days Since Visit"] >= 30:
        return "Medium"

    return "Low"


my_outlets["Priority"] = my_outlets.apply(get_priority, axis=1)

priority_order = {"High": 0, "Medium": 1, "Low": 2}
my_outlets["Priority Order"] = my_outlets["Priority"].map(priority_order)

my_outlets = my_outlets.sort_values(
    ["Priority Order", "Days Since Visit"],
    ascending=[True, False],
    na_position="first"
)


# ==========================================
# 9. PRIORITY SUMMARY
# ==========================================
st.divider()
st.subheader("🎯 Visit Priority Summary")

high = int((my_outlets["Priority"] == "High").sum())
medium = int((my_outlets["Priority"] == "Medium").sum())
low = int((my_outlets["Priority"] == "Low").sum())

col1, col2, col3 = st.columns(3)
col1.metric("🔴 High Priority", high)
col2.metric("🟡 Medium Priority", medium)
col3.metric("🟢 Low Priority", low)


# ==========================================
# 10. OUTLET LIST AND FILTER
# ==========================================
st.divider()
st.subheader("🏪 Your Outlets")

display_columns = [
    "Outlet Code", "Outlet Name", "Type", "Town", "Status",
    "Latest Billing", "Last Visit", "Days Since Visit", "Priority"
]

available_display_columns = [
    col for col in display_columns if col in my_outlets.columns
]

st.dataframe(
    my_outlets[available_display_columns],
    use_container_width=True,
    hide_index=True
)

st.subheader("🔍 Filter Outlets")

selected_priority = st.selectbox(
    "Select Priority",
    ["All", "High", "Medium", "Low"]
)

if selected_priority == "All":
    filtered_outlets = my_outlets
else:
    filtered_outlets = my_outlets[
        my_outlets["Priority"] == selected_priority
    ]

st.dataframe(
    filtered_outlets[available_display_columns],
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 11. OUTLET SELECTION AND VISIT MANAGEMENT
# ==========================================
st.divider()
st.header("🏪 Outlet Visit Management")

location_status = "Location unavailable"
distance = None
bdm_lat = None
bdm_lon = None

if my_outlets.empty:
    st.warning(
        "No outlets are provisionally assigned to this BDM based on the "
        "historical visit log."
    )

else:
    outlet_codes = my_outlets["Outlet Code"].dropna().tolist()

    outlet_names = (
        my_outlets.set_index("Outlet Code")["Outlet Name"]
        .fillna("Unknown Outlet")
        .astype(str)
        .to_dict()
    )

    selected_outlet_code = st.selectbox(
        "Select an outlet to visit",
        outlet_codes,
        format_func=lambda code: (
            f"{outlet_names.get(code, 'Unknown Outlet')} ({code})"
        )
    )

    selected_outlet = my_outlets[
        my_outlets["Outlet Code"] == selected_outlet_code
    ].iloc[0]

    st.subheader("📋 Outlet Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Outlet Name",
        outlet_names.get(selected_outlet_code, "Unknown")
    )

    col2.metric(
        "Outlet Type",
        str(selected_outlet.get("Type", "Unknown"))
    )

    col3.metric(
        "Visit Priority",
        str(selected_outlet.get("Priority", "Unknown"))
    )

    col1, col2, col3 = st.columns(3)

    col1.write("**Outlet Code:**")
    col1.write(selected_outlet.get("Outlet Code", ""))

    col2.write("**Town:**")
    col2.write(selected_outlet.get("Town", ""))

    col3.write("**Status:**")
    col3.write(selected_outlet.get("Status", ""))


    # ======================================
    # 12. SELECTED OUTLET BILLING HISTORY
    # ======================================
    st.subheader("📈 Outlet Billing History")

    outlet_billing = billing[
        billing["Outlet Code"] == selected_outlet_code
    ].sort_values("Month")

    if not outlet_billing.empty:

        billing_display = outlet_billing[
            ["Month", "Units", "Value"]
        ].copy()

        billing_display["Month"] = (
            billing_display["Month"].dt.strftime("%B %Y")
        )

        st.dataframe(
            billing_display,
            use_container_width=True,
            hide_index=True
        )

        st.line_chart(
            outlet_billing.set_index("Month")["Value"]
        )

    else:
        st.warning("No billing history available for this outlet.")


    # ======================================
    # 13. PREVIOUS VISITS TO THIS OUTLET
    # ======================================
    st.subheader("🕘 Previous Visits to This Outlet")

    outlet_previous_visits = visits[
        visits["Outlet Code"] == selected_outlet_code
    ].copy()

    if not outlet_previous_visits.empty:

        previous_columns = [
            col for col in [
                "BDM Name",
                "Visit Date",
                "Check In",
                "Duration (mins)",
                "Purpose",
                "Remarks"
            ]
            if col in outlet_previous_visits.columns
        ]

        st.dataframe(
            outlet_previous_visits.sort_values(
                "Visit Date",
                ascending=False
            )[previous_columns],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No historical visits are available for this outlet.")

# =========================================================
# AI VISIT ADVISOR + ACTION TRACKER
# =========================================================

st.divider()
st.header("🤖 AI-Powered Outlet Intelligence")

st.write(
    "Analyze outlet performance, understand business concerns "
    "and generate actionable recommendations for your next visit."
)

selected_code = str(selected_outlet_code).strip()

# =========================================================
# DATABASE INITIALIZATION
# =========================================================

conn = sqlite3.connect("bdm_visits.db")

conn.execute("""
    CREATE TABLE IF NOT EXISTS ai_action_tracker (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        outlet_code TEXT NOT NULL,
        action TEXT NOT NULL,
        status TEXT DEFAULT 'Pending',
        remarks TEXT DEFAULT '',
        created_at TEXT,
        updated_at TEXT,
        UNIQUE(outlet_code, action)
    )
""")

conn.commit()


# =========================================================
# GENERATE AI RECOMMENDATIONS
# =========================================================

if st.button(
    "✨ Generate AI Visit Recommendations",
    key="generate_ai_recommendations"
):

    try:

        if "GEMINI_API_KEY" not in st.secrets:
            st.error("Gemini API key is missing.")
            st.stop()

        with st.spinner("Analyzing outlet business data..."):

            client = genai.Client(
                api_key=st.secrets["GEMINI_API_KEY"]
            )

            # ---------------------------------------------
            # 1. CURRENT DATE
            # ---------------------------------------------

            today = datetime.now(
                ZoneInfo("Asia/Kolkata")
            ).date()

            # ---------------------------------------------
            # 2. CLEAN BILLING DATA
            # ---------------------------------------------

            billing_clean = billing.copy()

            billing_clean["Outlet Code"] = (
                billing_clean["Outlet Code"]
                .astype(str)
                .str.strip()
            )

            billing_clean["Month"] = pd.to_datetime(
                billing_clean["Month"],
                errors="coerce"
            )

            billing_clean["Units"] = pd.to_numeric(
                billing_clean["Units"],
                errors="coerce"
            ).fillna(0)

            billing_clean["Value"] = pd.to_numeric(
                billing_clean["Value"],
                errors="coerce"
            ).fillna(0)

            outlet_billing = billing_clean[
                billing_clean["Outlet Code"] == selected_code
            ].copy()

            outlet_billing = outlet_billing.dropna(
                subset=["Month"]
            )

            outlet_billing = outlet_billing.sort_values("Month")

            billing_records = []

            for _, row in outlet_billing.iterrows():

                billing_records.append({
                    "Month": row["Month"].strftime("%Y-%m"),
                    "Units": int(row["Units"]),
                    "Value": float(row["Value"])
                })

            # ---------------------------------------------
            # 3. BILLING METRICS
            # ---------------------------------------------

            total_billing = float(
                outlet_billing["Value"].sum()
            )

            total_units = int(
                outlet_billing["Units"].sum()
            )

            billing_count = len(outlet_billing)

            average_billing = (
                total_billing / billing_count
                if billing_count else 0
            )

            all_months = billing_clean["Month"].dropna()

            dataset_latest_month = (
                all_months.max()
                if not all_months.empty else None
            )

            outlet_latest_month = (
                outlet_billing["Month"].max()
                if not outlet_billing.empty else None
            )

            # Best month

            if not outlet_billing.empty:

                best_row = outlet_billing.loc[
                    outlet_billing["Value"].idxmax()
                ]

                best_month = {
                    "Month": best_row["Month"].strftime("%Y-%m"),
                    "Value": float(best_row["Value"])
                }

            else:

                best_month = "No billing records"

            # Month-on-month growth

            monthly_growth = []

            for i in range(1, len(outlet_billing)):

                previous = float(
                    outlet_billing.iloc[i - 1]["Value"]
                )

                current = float(
                    outlet_billing.iloc[i]["Value"]
                )

                month = outlet_billing.iloc[i]["Month"].strftime(
                    "%Y-%m"
                )

                if previous > 0:

                    growth = (
                        (current - previous) / previous
                    ) * 100

                    growth = round(growth, 2)

                else:

                    growth = None

                monthly_growth.append({
                    "Month": month,
                    "Growth Percentage": growth
                })

            # Billing inactivity

            if (
                outlet_latest_month is not None
                and dataset_latest_month is not None
            ):

                inactivity = (
                    (dataset_latest_month.year - outlet_latest_month.year) * 12
                    + dataset_latest_month.month
                    - outlet_latest_month.month
                )

            else:

                inactivity = None

            # ---------------------------------------------
            # 4. CLEAN VISIT DATA
            # ---------------------------------------------

            visits_clean = visits.copy()

            visits_clean["Outlet Code"] = (
                visits_clean["Outlet Code"]
                .astype(str)
                .str.strip()
            )

            visits_clean["Visit Date"] = pd.to_datetime(
                visits_clean["Visit Date"],
                format="mixed",
                dayfirst=True,
                errors="coerce"
            )

            previous_visits = visits_clean[
                visits_clean["Outlet Code"] == selected_code
            ].copy()

            previous_visits = previous_visits.dropna(
                subset=["Visit Date"]
            )

            previous_visits = previous_visits.sort_values(
                "Visit Date",
                ascending=False
            )

            # ---------------------------------------------
            # 5. VISIT METRICS
            # ---------------------------------------------

            if not previous_visits.empty:

                latest_visit = (
                    previous_visits.iloc[0]["Visit Date"].date()
                )

                days_since_visit = (
                    today - latest_visit
                ).days

            else:

                latest_visit = None
                days_since_visit = None

            recent_visits = previous_visits.head(10)

            visit_records = []

            for _, row in recent_visits.iterrows():

                def safe_value(value):

                    if pd.isna(value):
                        return "Not recorded"

                    return str(value)

                visit_records.append({

                    "Date": row["Visit Date"].strftime("%Y-%m-%d"),

                    "BDM": safe_value(row.get("BDM Name")),

                    "Purpose": safe_value(row.get("Purpose")),

                    "Remarks": safe_value(row.get("Remarks"))

                })

            # ---------------------------------------------
            # 6. OUTLET INFORMATION
            # ---------------------------------------------

            outlet_information = {

                "Outlet Name": str(
                    selected_outlet.get("Outlet Name", "Unknown")
                ),

                "Outlet Code": selected_code,

                "Type": str(
                    selected_outlet.get("Type", "Unknown")
                ),

                "Town": str(
                    selected_outlet.get("Town", "Unknown")
                ),

                "Status": str(
                    selected_outlet.get("Status", "Unknown")
                ),

                "Priority": str(
                    selected_outlet.get("Priority", "Unknown")
                )

            }

            billing_summary = {

                "Total Billing": total_billing,

                "Total Units": total_units,

                "Billing Records": billing_count,

                "Average Monthly Billing": round(
                    average_billing, 2
                ),

                "Best Performing Month": best_month,

                "Latest Outlet Billing Month": (
                    outlet_latest_month.strftime("%Y-%m")
                    if outlet_latest_month is not None
                    else "No records"
                ),

                "Latest Dataset Month": (
                    dataset_latest_month.strftime("%Y-%m")
                    if dataset_latest_month is not None
                    else "Unavailable"
                ),

                "Billing Inactivity Months": inactivity,

                "Monthly Growth": monthly_growth,

                "Monthly Records": billing_records

            }

            visit_summary = {

                "Total Historical Visits": len(previous_visits),

                "Latest Visit": (
                    latest_visit.strftime("%Y-%m-%d")
                    if latest_visit else "Never visited"
                ),

                "Days Since Last Visit": (
                    days_since_visit
                    if days_since_visit is not None
                    else "No previous visits"
                ),

                "Recent Visits": visit_records

            }

            # ---------------------------------------------
            # 7. AI PROMPT
            # ---------------------------------------------

            prompt = f"""
You are a Business Development Advisor for an
Apple iPhone distributor in Tamil Nadu.

Analyze the following outlet information.

CURRENT DATE:
{today}

OUTLET INFORMATION:
{json.dumps(outlet_information, indent=2)}

BILLING SUMMARY:
{json.dumps(billing_summary, indent=2)}

VISIT SUMMARY:
{json.dumps(visit_summary, indent=2)}

Prepare a professional report with these sections:

1. BUSINESS PERFORMANCE
Explain sales trends, billing, units and inactivity.

2. POTENTIAL CONCERNS
Identify possible concerns using visit history and billing.

3. RECOMMENDED DISCUSSION POINTS
Give four specific questions for the BDM.

4. SUGGESTED ACTIONS
Give five practical actions for the BDM.

IMPORTANT:
- Use only the supplied data.
- Do not invent sales, stock or payment details.
- Do not treat missing billing as zero sales.
- Historical complaints are not necessarily unresolved.
- Use Python-calculated numerical metrics.
- Do not recalculate dates.
- Clearly distinguish facts from assumptions.
- Keep recommendations practical.
"""

            # ---------------------------------------------
            # 8. GEMINI GENERATION
            # ---------------------------------------------

            models_to_try = [
                "gemini-3.8-flash",
                "gemini-3.5-flash-lite"
            ]

            response = None
            successful_model = None

            for model_name in models_to_try:

                for attempt in range(3):

                    try:

                        response = client.models.generate_content(
                            model=model_name,
                            contents=prompt
                        )

                        successful_model = model_name
                        break

                    except Exception as error:

                        error_message = str(error)

                        if (
                            "503" in error_message
                            or "429" in error_message
                            or "UNAVAILABLE" in error_message
                            or "RESOURCE_EXHAUSTED" in error_message
                        ):

                            if attempt < 2:

                                time.sleep(2 ** (attempt + 1))
                                continue

                            break

                        raise

                if response is not None:
                    break

            # ---------------------------------------------
            # 9. DISPLAY AI RESPONSE
            # ---------------------------------------------

            if response is None or not response.text:

                st.error(
                    "Gemini is currently unavailable. "
                    "Please try again later."
                )

            else:

                st.success("AI analysis completed!")

                st.caption(
                    f"AI Model Used: {successful_model}"
                )

                st.subheader("✨ AI Visit Recommendations")

                st.markdown(response.text)

                # -----------------------------------------
                # 10. CREATE ACTION ITEMS
                # -----------------------------------------

                actions = [

                    "Contact outlet owner and schedule a follow-up visit",

                    "Verify current iPhone stock and inventory requirements",

                    "Inspect product display and merchandising compliance",

                    "Discuss distributor schemes and billing opportunities",

                    "Verify the status of historical collection issues"

                ]

                for action in actions:

                    conn.execute("""
                        INSERT OR IGNORE INTO ai_action_tracker
                        (
                            outlet_code,
                            action,
                            status,
                            remarks,
                            created_at,
                            updated_at
                        )
                        VALUES (?, ?, 'Pending', '', datetime('now'),
                                datetime('now'))
                    """, (selected_code, action))

                conn.commit()

                st.success(
                    "Outlet action items have been added to the tracker."
                )

                st.session_state["ai_generated_outlet"] = selected_code

                # -----------------------------------------
                # 11. SHOW BUSINESS METRICS
                # -----------------------------------------

                with st.expander("📊 View Calculated Business Metrics"):

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Total Billing",
                        f"₹{total_billing:,.0f}"
                    )

                    col2.metric(
                        "Total Units",
                        total_units
                    )

                    col1.metric(
                        "Average Monthly Billing",
                        f"₹{average_billing:,.0f}"
                    )

                    col2.metric(
                        "Historical Visits",
                        len(previous_visits)
                    )

                    st.write("Monthly Growth")
                    st.json(monthly_growth)

                    st.write("Billing Inactivity")
                    st.write(inactivity)

                    st.write("Days Since Last Visit")
                    st.write(days_since_visit)

                with st.expander("📁 View Data Used for AI Analysis"):

                    st.write("Billing History")

                    st.dataframe(
                        outlet_billing,
                        use_container_width=True
                    )

                    st.write("Previous Visits")

                    st.dataframe(
                        previous_visits,
                        use_container_width=True
                    )

    except Exception as e:

        st.error("Unable to generate AI recommendations.")

        st.caption(str(e))


# =========================================================
# AI VISIT ACTION TRACKER
# =========================================================

st.divider()
st.header("📋 AI Visit Action Tracker")

st.write(
    "Track recommended activities and monitor their completion."
)

# Always load actions for the currently selected outlet.
# This allows previously saved actions to remain visible
# after a refresh or application restart.

action_df = pd.read_sql_query("""
    SELECT
        id,
        action AS 'Recommended Action',
        status AS 'Status',
        remarks AS 'BDM Remarks'
    FROM ai_action_tracker
    WHERE outlet_code = ?
    ORDER BY id
""", conn, params=(selected_code,))

if not action_df.empty:

    # ---------------------------------------------
    # ACTION METRICS
    # ---------------------------------------------

    total_actions = len(action_df)

    completed_actions = len(
        action_df[action_df["Status"] == "Completed"]
    )

    pending_actions = len(
        action_df[action_df["Status"] == "Pending"]
    )

    in_progress_actions = len(
        action_df[action_df["Status"] == "In Progress"]
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Actions", total_actions)

    col2.metric("Completed", completed_actions)

    col3.metric("In Progress", in_progress_actions)

    col4.metric("Pending", pending_actions)

    # ---------------------------------------------
    # COMPLETION PROGRESS
    # ---------------------------------------------

    progress = (
        completed_actions / total_actions
        if total_actions > 0 else 0
    )

    st.write("### Completion Progress")

    st.progress(progress)

    st.write(
        f"{completed_actions} of {total_actions} actions completed."
    )

    # ---------------------------------------------
    # EDITABLE ACTION TABLE
    # ---------------------------------------------

    st.write("### Update Action Status")

    edited_df = st.data_editor(

        action_df[
            [
                "Recommended Action",
                "Status",
                "BDM Remarks"
            ]
        ],

        use_container_width=True,

        hide_index=True,

        disabled=["Recommended Action"],

        column_config={

            "Status": st.column_config.SelectboxColumn(
                "Status",
                options=[
                    "Pending",
                    "In Progress",
                    "Completed"
                ],
                required=True
            ),

            "BDM Remarks": st.column_config.TextColumn(
                "BDM Remarks",
                help="Record your observations and follow-up details."
            )

        },

        key=f"action_editor_{selected_code}"

    )

    # ---------------------------------------------
    # SAVE ACTION UPDATES
    # ---------------------------------------------

    if st.button(
        "💾 Save Action Updates",
        key=f"save_actions_{selected_code}"
    ):

        for index, row in edited_df.iterrows():

            action_id = int(
                action_df.iloc[index]["id"]
            )

            conn.execute("""
                UPDATE ai_action_tracker
                SET status = ?,
                    remarks = ?,
                    updated_at = datetime('now')
                WHERE id = ?
            """, (

                row["Status"],

                row["BDM Remarks"],

                action_id

            ))

        conn.commit()

        st.success("Action updates saved successfully!")

        st.rerun()

else:

    st.info(
        "No action items are available for this outlet. "
        "Generate AI recommendations first."
    )


    conn.close()
    # ======================================
    # 14. GPS VERIFICATION
    # ======================================
    st.divider()
    st.header("📍 Visit Location Verification")

    st.write(
        "Capture your current location to check proximity to the selected outlet. "
        "GPS is supporting evidence only and does not prove a physical visit."
    )

    location = streamlit_geolocation()

    if (
        location
        and location.get("latitude") is not None
        and location.get("longitude") is not None
    ):

        try:
            bdm_lat = float(location["latitude"])
            bdm_lon = float(location["longitude"])

            gps_accuracy = location.get("accuracy")

            st.write("GPS Latitude:", bdm_lat)
            st.write("GPS Longitude:", bdm_lon)

            if gps_accuracy is not None:
                st.write(
                    "GPS Accuracy:",
                    f"{gps_accuracy} metres"
                )

            outlet_lat = selected_outlet.get("Latitude")
            outlet_lon = selected_outlet.get("Longitude")

            if pd.isna(outlet_lat) or pd.isna(outlet_lon):

                location_status = "Outlet coordinates unavailable"

                st.warning(
                    "Outlet GPS coordinates are unavailable."
                )

            elif gps_accuracy is not None and float(gps_accuracy) > 500:

                location_status = "Low GPS accuracy"

                st.warning(
                    "GPS accuracy is too low for reliable proximity checking."
                )

            else:

                def calculate_distance(lat1, lon1, lat2, lon2):

                    earth_radius = 6371000

                    lat1, lon1, lat2, lon2 = map(
                        radians,
                        [lat1, lon1, lat2, lon2]
                    )

                    dlat = lat2 - lat1
                    dlon = lon2 - lon1

                    a = (
                        sin(dlat / 2) ** 2
                        + cos(lat1)
                        * cos(lat2)
                        * sin(dlon / 2) ** 2
                    )

                    c = 2 * atan2(
                        sqrt(a),
                        sqrt(1 - a)
                    )

                    return earth_radius * c

                distance = calculate_distance(
                    bdm_lat,
                    bdm_lon,
                    float(outlet_lat),
                    float(outlet_lon)
                )

                st.metric(
                    "Distance from outlet",
                    f"{distance:.1f} metres"
                )

                if distance <= 150:

                    location_status = "Near outlet"

                    st.success(
                        "🟢 GPS location is near the outlet."
                    )

                else:

                    location_status = "Away from outlet"

                    st.warning(
                        "📍 GPS location is away from the outlet."
                    )

        except (TypeError, ValueError):

            location_status = "Invalid GPS data"

            st.warning(
                "The browser returned invalid GPS information."
            )

    else:

        location_status = "Location unavailable"

        st.warning(
            "Location unavailable. You can still save the visit. "
            "Check browser and device location settings if needed."
        )

    st.info(f"Location Status: {location_status}")


    # ======================================
    # 15. TYPE-SPECIFIC CHECKLIST
    # ======================================
    st.divider()
    st.header("📝 Visit Checklist")

    outlet_type = selected_outlet.get("Type", "")

    checklists = {

        "General Trade": [
            "Is sufficient stock available?",
            "Are product prices competitive?",
            "Any competitor activity?",
            "Are there pending payments?",
            "Is the outlet planning a new order?"
        ],

        "Mobile Specialist": [
            "Is sufficient stock available?",
            "Is the outlet aware of current offers?",
            "How are product sales performing?",
            "Any competitor activity?",
            "Is the outlet planning a new order?"
        ],

        "Premium Reseller": [
            "Are products displayed properly?",
            "Is sufficient stock available?",
            "What is the customer feedback?",
            "How are premium product sales performing?",
            "Is the outlet planning a new order?"
        ],

        "Multi-Yard": [
            "Is sufficient stock available?",
            "Is inventory properly managed?",
            "Are product prices competitive?",
            "Are there pending payments?",
            "Is a new order required?"
        ]

    }

    questions = checklists.get(
        outlet_type,
        [
            "Is sufficient stock available?",
            "Any customer complaints?",
            "Any competitor activity?",
            "Are there pending payments?",
            "Is a new order required?"
        ]
    )


    # ======================================
    # 16. VISIT RECORDING
    # ======================================
    st.divider()
    st.header("📋 Record Visit Details")

    with st.form("visit_form"):

        st.subheader("Checklist")

        checklist_answers = {}

        for i, question in enumerate(questions):

            checklist_answers[question] = st.radio(
                question,
                ["Yes", "No", "Not Applicable"],
                horizontal=True,
                key=f"check_{selected_outlet_code}_{i}"
            )

        st.subheader("Payment Details")

        payment = st.number_input(
            "Payment collected (₹)",
            min_value=0.0,
            value=0.0,
            step=500.0
        )

        st.subheader("Order Details")

        order_taken = st.radio(
            "Was an order placed?",
            ["Yes", "No"],
            horizontal=True
        )

        order_value = st.number_input(
            "Order value (₹)",
            min_value=0.0,
            value=0.0,
            step=500.0
        )

        st.subheader("Issues and Follow-up")

        issues = st.text_area(
            "Issues reported by the outlet"
        )

        remarks = st.text_area(
            "Additional visit remarks"
        )

        followup_date = st.date_input(
            "Follow-up date"
        )

        submitted = st.form_submit_button(
            "💾 Save Visit"
        )


    if submitted:

        saved_order_value = (
            order_value if order_taken == "Yes" else 0.0
        )

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO visit_records (
                bdm_name,
                outlet_code,
                outlet_name,
                visit_time,
                checklist,
                payment,
                order_taken,
                order_value,
                issues,
                remarks,
                followup_date,
                latitude,
                longitude,
                distance,
                location_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (

            selected_bdm,
            selected_outlet_code,
            outlet_names.get(
                selected_outlet_code,
                "Unknown Outlet"
            ),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            json.dumps(checklist_answers),
            payment,
            order_taken,
            saved_order_value,
            issues,
            remarks,
            str(followup_date),
            bdm_lat,
            bdm_lon,
            distance,
            location_status

        ))

        conn.commit()
        conn.close()

        st.success(
            "✅ Visit record saved successfully!"
        )

        st.info(
            f"Location status recorded: {location_status}"
        )


# ==========================================
# 17. COMBINED VISIT HISTORY
# ==========================================
st.divider()
st.header("📚 Visit History")

st.caption(
    "This view combines the supplied historical visit-log.csv records "
    "with new visits saved through this app. Historical records do not "
    "contain payment, order or GPS fields, so those values are shown as unavailable."
)


# Historical visits from the supplied CSV.
historical_history = visits[
    visits["BDM Name"].astype(str) == str(selected_bdm)
].copy()

historical_history["Visit Date"] = (
    historical_history["Visit Date"].dt.strftime("%Y-%m-%d")
)

historical_history = historical_history.rename(columns={

    "BDM Name": "BDM",
    "Outlet Name": "Outlet",
    "Outlet Code": "Outlet Code",
    "Visit Date": "Visit Date",
    "Duration (mins)": "Duration (mins)",
    "Purpose": "Purpose",
    "Remarks": "Remarks"

})

historical_history["Visit Source"] = "Historical dataset"

historical_history["Payment Collected"] = pd.NA
historical_history["Order Placed"] = "Not available"
historical_history["Order Value"] = pd.NA
historical_history["Issues"] = pd.NA
historical_history["Follow-up Date"] = pd.NA

historical_history["Location Status"] = (
    "Not captured in historical data"
)

historical_history["Distance (metres)"] = pd.NA


historical_columns = [

    "BDM",
    "Outlet",
    "Outlet Code",
    "Visit Date",
    "Visit Source",
    "Duration (mins)",
    "Purpose",
    "Payment Collected",
    "Order Placed",
    "Order Value",
    "Issues",
    "Remarks",
    "Follow-up Date",
    "Location Status",
    "Distance (metres)"

]

historical_history = historical_history.reindex(
    columns=historical_columns
)


# New visits saved through this app.
conn = sqlite3.connect(DB_PATH)

new_history = pd.read_sql_query("""

    SELECT
        bdm_name AS 'BDM',
        outlet_name AS 'Outlet',
        outlet_code AS 'Outlet Code',
        visit_time AS 'Visit Date',
        payment AS 'Payment Collected',
        order_taken AS 'Order Placed',
        order_value AS 'Order Value',
        issues AS 'Issues',
        remarks AS 'Remarks',
        followup_date AS 'Follow-up Date',
        location_status AS 'Location Status',
        distance AS 'Distance (metres)'

    FROM visit_records

    WHERE bdm_name = ?

    ORDER BY visit_time DESC

""", conn, params=(selected_bdm,))

conn.close()

new_history["Visit Source"] = "Recorded in app"

new_history["Duration (mins)"] = pd.NA
new_history["Purpose"] = "BDM visit"

new_history = new_history.reindex(
    columns=historical_columns
)


# Combine historical and newly recorded visits.
combined_history = pd.concat(
    [historical_history, new_history],
    ignore_index=True
)


if not combined_history.empty:

    combined_history["_sort_date"] = pd.to_datetime(
        combined_history["Visit Date"],
        errors="coerce",
        format="mixed"
    )

    combined_history = (
        combined_history.sort_values(
            "_sort_date",
            ascending=False
        )
        .drop(columns=["_sort_date"])
    )

    st.success(
        f"Showing {len(historical_history)} historical visits and "
        f"{len(new_history)} visits recorded through the app."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Historical Visits",
        len(historical_history)
    )

    col2.metric(
        "New App Visits",
        len(new_history)
    )

    col3.metric(
        "Total Visits",
        len(combined_history)
    )

    st.dataframe(
        combined_history,
        use_container_width=True,
        hide_index=True
    )

    if not new_history.empty:

        st.metric(
            "Payment Collected Through App",
            f"₹{pd.to_numeric(new_history['Payment Collected'], errors='coerce').fillna(0).sum():,.2f}"
        )

else:

    st.info(
        "No historical or newly recorded visits were found for this BDM."
    )


# ==========================================
# 18. APPLICATION NOTE
# ==========================================
st.divider()

st.caption(
    "Note: Outlet ownership is provisionally inferred from historical visit "
    "frequency, not official assignment data. Visit recency uses the latest "
    "date in the supplied dataset. Historical visit records are read directly "
    "from visit-log.csv and are not inserted into the new-visit database. "
    "GPS proximity is supporting evidence, not proof of a physical visit; "
    "GPS may not distinguish adjacent outlets."
)