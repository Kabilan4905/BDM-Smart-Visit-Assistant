# BDM Smart Visit Assistant

An AI-powered Business Development Manager (BDM) visit planning and outlet intelligence application built using Python and Streamlit.

The application helps BDMs manage outlet visits, understand billing performance, identify inactive outlets, generate AI-based business insights, track recommended actions, and maintain visit records.

## 1. Problem Statement

A Business Development Manager handling multiple retail outlets needs to monitor billing performance, identify outlets with declining business, plan follow-up visits, maintain outlet relationships, and record visit outcomes.

Managing these activities manually across hundreds of outlets can be time-consuming and may result in missed opportunities.

The BDM Smart Visit Assistant provides a centralized application to analyze outlet performance, prioritize visits, support field activities, and track follow-up actions using historical business data and AI-generated insights.

## 2. Key Features

### Business Performance Dashboard
- View outlet and BDM information.
- Analyze monthly billing trends.
- Track billing value and units.
- Identify currently billing, stopped billing, and non-billing outlets.
- Review historical outlet performance.

### Outlet Visit Prioritization
- Identify outlets requiring attention.
- Consider billing activity and historical visit information.
- Support follow-up planning for inactive and low-performing outlets.
- Display outlet-specific business information before a visit.

### Gemini AI Outlet Intelligence
- Generate AI-based business summaries.
- Analyze billing trends and outlet performance.
- Identify potential business concerns.
- Suggest follow-up opportunities and actions.
- Use calculated business metrics as context for AI analysis.

### AI Visit Action Tracker
- Maintain outlet-specific recommended activities.
- Track actions using Pending, In Progress, and Completed statuses.
- Add remarks to individual actions.
- Persist action status and remarks using SQLite.
- View action completion summaries.

### Visit Management
- Display a visit checklist based on outlet type.
- Record visit outcomes.
- Capture payment collection details.
- Record whether an order was taken and its value.
- Add outlet issues, remarks, and follow-up dates.
- Save visit records to a local SQLite database.

### GPS-Based Visit Verification
- Capture browser location when permission is available.
- Calculate the distance between the current location and outlet coordinates.
- Display proximity information.
- Record GPS coordinates and location status when available.

GPS information is treated as supporting evidence only. The application allows visits to be recorded even when GPS is unavailable.

### Visit History
- Display supplied historical visit records.
- Combine historical records with newly recorded application visits.
- Filter visits by BDM and outlet.
- Maintain new visit records separately from the original CSV dataset.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development and data processing |
| Streamlit | Interactive web application |
| Pandas | Dataset processing and analysis |
| Matplotlib | Billing trend visualization |
| SQLite | Visit and action tracker persistence |
| Google Gemini API | AI-generated outlet intelligence |
| Streamlit Geolocation | Browser-based location capture |

## 4. Dataset Information

The application uses the following supplied datasets:

| Dataset | Description | Records |
|---|---|---:|
| `bdms.csv` | BDM profiles and territories | 12 |
| `outlets.csv` | Outlet details and metadata | 820 |
| `billing-monthly.csv` | Monthly billing value and units | 2,142 |
| `visit-log.csv` | Historical outlet visit records | 5,904 |

The datasets contain information about BDMs, outlet profiles, billing performance, and historical visits.

## 5. Project Structure

```text
BDM-Smart-Visit-Assistant/
│
├── app.py
├── analysis.py
├── explore.py
├── priority_analysis.py
├── validation.py
├── visit_analysis.py
├── visit_recency.py
├── combined_analysis.py
├── bdm_assignment_analysis.py
├── check_bdm_ties.py
├── check_reactivated.py
├── test_gemini.py
│
├── data/
│   ├── bdms.csv
│   ├── outlets.csv
│   ├── billing-monthly.csv
│   └── visit-log.csv
│
├── .streamlit/
│   └── secrets.toml
│
├── requirements.txt
├── README.md
├── AI-USAGE.md
└── .gitignore
```

The SQLite database is created locally when the application runs.

## 6. Installation and Setup

### Prerequisites
- Python 3.10 or later
- Git
- Google Gemini API key

### Clone the Repository

```bash
git clone https://github.com/Kabilan4905/BDM-Smart-Visit-Assistant.git
cd BDM-Smart-Visit-Assistant
```

### Create a Virtual Environment

Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Gemini API

Create a folder named `.streamlit` in the project root if it does not already exist.

Inside it, create `secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Replace the placeholder with your own Gemini API key.

Do not upload this file or expose the API key publicly.

### Run the Application

```bash
streamlit run app.py
```

The application will open in the browser at the local Streamlit address.

## 7. How to Use

1. Launch the application.
2. Select a BDM to view the associated outlet information.
3. Select an outlet to review its profile and billing history.
4. Examine visit history and business performance.
5. Generate Gemini AI Outlet Intelligence for business insights.
6. Review the recommended actions in the AI Visit Action Tracker.
7. Update action status and add remarks.
8. Start a visit and complete the outlet-specific checklist.
9. Record payment, order, issues, remarks, and follow-up details.
10. Save the visit and review it in Visit History.

## 8. Assumptions and Limitations

- Outlet ownership is provisionally inferred from historical visit patterns where official ownership information is unavailable.
- Historical visit data is read from the supplied CSV and is not modified by the application.
- New visits and action tracker updates are stored in a local SQLite database.
- The application is designed as a local prototype and does not provide centralized multi-user database synchronization.
- Browser GPS depends on device support, browser permissions, and location accuracy.
- Some outlet records may have missing coordinates or incomplete metadata.
- AI-generated insights are advisory and should be verified by the BDM before taking business decisions.
- The Gemini API requires a valid API key and internet connectivity.

## 9. Future Improvements

- Centralized cloud database for multiple BDMs.
- Official BDM-to-outlet mapping.
- Improved visit route planning and optimization.
- Advanced outlet sales forecasting.
- Automated alerts for inactive and declining outlets.
- Role-based access and authentication.
- Mobile-friendly field visit interface.
- Integration with distributor billing and CRM systems.

## 10. Conclusion

The BDM Smart Visit Assistant combines business data analysis, AI-generated intelligence, visit management, and action tracking into a single application.

It helps BDMs understand outlet performance, prioritize follow-up activities, maintain visit records, and make more informed business decisions.

## GitHub Repository

https://github.com/Kabilan4905/BDM-Smart-Visit-Assistant