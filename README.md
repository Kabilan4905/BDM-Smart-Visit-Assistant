# 📱 BDM Smart Visit Assistant

An intelligent outlet visit management and business analysis application designed to help Business Development Managers (BDMs) manage outlet visits, understand business performance, and make better decisions using historical data and AI-powered recommendations.

## 1. Problem Statement

Business Development Managers working with an Apple iPhone distributor are responsible for visiting retail outlets, monitoring sales performance, collecting payments, taking orders, and maintaining relationships with retailers.

However, managing hundreds of outlets creates several challenges:

- Difficulty identifying outlets that require immediate attention.
- Limited visibility into outlet-wise billing performance.
- Time-consuming analysis of historical visit records.
- Inconsistent visit tracking and verification.
- Lack of structured follow-up and action tracking.

The BDM Smart Visit Assistant addresses these challenges through a centralized application that combines outlet information, billing analytics, visit management, and AI-powered business insights.

## 2. Key Features

### 📊 Dataset Overview
- Displays total outlets, BDMs, billing records, and historical visits.
- Provides a centralized view of the supplied business datasets.

### 👤 BDM Profile Selection
- Allows BDMs to select their profiles.
- Provides provisional outlet assignments based on historical visit patterns.
- Displays assigned outlets and their priorities.

### 🎯 Outlet Prioritization
- Categorizes outlets into High, Medium, and Low priority.
- Helps BDMs identify outlets that may require attention.

### 📈 Billing Analysis
- Displays outlet-wise billing history.
- Shows monthly billing values and units.
- Helps identify sales trends and business opportunities.

### 🏪 Outlet Visit Management
- Displays outlet information, including name, type, town, and status.
- Provides outlet-type-specific visit checklists.
- Captures payment details, orders, issues, remarks, and follow-up dates.

### 📍 GPS-Based Visit Verification
- Uses browser geolocation to capture the BDM's current coordinates.
- Calculates the distance between the BDM and the selected outlet.
- Displays location status based on the configured proximity threshold.
- Treats GPS as supporting evidence rather than definitive proof of a visit.

### 🕘 Visit History
- Displays historical visits from the supplied dataset.
- Combines historical records with newly recorded application visits.
- Maintains newly submitted visits in SQLite.

### 🤖 AI-Powered Outlet Intelligence
- Uses Google Gemini to analyze outlet performance.
- Summarizes billing trends and historical visit information.
- Identifies potential business concerns.
- Generates recommendations to support the BDM's next visit.

### 📋 AI Visit Action Tracker
- Maintains recommended activities for each outlet.
- Tracks Pending, In Progress, and Completed actions.
- Allows BDMs to add remarks.
- Saves action updates in SQLite.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| Pandas | Dataset processing and analysis |
| SQLite | Visit records and action tracking |
| Google Gemini API | AI-powered outlet intelligence |
| Streamlit Geolocation | Browser-based location capture |
| Matplotlib | Data visualization |

## 4. Project Structure

```text
Intersect-BDM-Assistant/
│
├── app.py
├── test_gemini.py
├── explore.py
│
├── data/
│   ├── bdms.csv
│   ├── billing-monthly.csv
│   ├── outlets.csv
│   └── visit-log.csv
│
├── .streamlit/
│   └── secrets.toml
│
├── bdm_visits.db
├── requirements.txt
├── README.md
└── AI-USAGE.md
```

The SQLite database is created automatically when the application runs for the first time.

## 5. Dataset Description

The application uses four supplied datasets:

| Dataset | Description |
|---|---|
| bdms.csv | BDM profiles and territory information |
| outlets.csv | Outlet details, type, location, and status |
| billing-monthly.csv | Monthly outlet billing information |
| visit-log.csv | Historical outlet visit records |

Dataset overview:

- 820 outlets
- 12 BDMs
- 2,142 billing records
- 5,904 historical visit records

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or later
- pip
- Google Gemini API key

### Step 1: Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Intersect-BDM-Assistant
```

### Step 2: Create a virtual environment

Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

Linux/macOS:

```bash
python -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Gemini API key

Create the following file:

`.streamlit/secrets.toml`

Add:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your API key or `secrets.toml` to GitHub.

### Step 5: Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 7. How to Use the Application

1. Launch the application.
2. Select your BDM profile.
3. View the provisionally assigned outlets.
4. Select an outlet based on its visit priority.
5. Review outlet details and billing history.
6. Generate AI-powered outlet intelligence.
7. Review and update recommended actions.
8. Complete the outlet visit checklist.
9. Record payments, orders, issues, and remarks.
10. Save the visit and review it in Visit History.

## 8. Assumptions and Limitations

### Assumptions

- Historical visit frequency is used to infer provisional BDM-to-outlet assignments.
- The supplied billing dataset represents the available billing period.
- AI recommendations are decision-support suggestions and should be validated by the BDM.
- GPS proximity is treated as supporting evidence of a visit.

### Limitations

- Provisional outlet assignments may not match official territory allocations.
- Some outlets have missing location coordinates or incomplete information.
- Browser geolocation depends on device capabilities and user permission.
- GPS proximity alone cannot distinguish adjacent retail outlets.
- AI-generated recommendations may occasionally be inaccurate.
- The current application does not provide centralized multi-user synchronization.

## 9. Future Improvements

- Integrate official BDM territory assignments.
- Improve outlet-specific AI action generation.
- Add centralized cloud database support.
- Introduce manager dashboards and performance reports.
- Improve visit verification using additional evidence.
- Add automated follow-up reminders.
- Support offline visit recording and synchronization.

## 10. Conclusion

The BDM Smart Visit Assistant brings outlet management, billing analysis, visit recording, location-based verification, and AI-powered business intelligence into one application.

It aims to reduce manual effort, improve outlet visit planning, and help Business Development Managers make more informed business decisions.