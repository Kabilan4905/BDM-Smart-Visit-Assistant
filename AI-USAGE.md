# AI Usage Documentation

## 1. AI Tools Used

The following AI tools were used during the development of the BDM Smart Visit Assistant:

| AI Tool | Purpose |
|---|---|
| ChatGPT | Application planning, Python development assistance, debugging, and documentation |
| Google Gemini API | Outlet performance analysis and business recommendations |

## 2. How AI Was Used

### Application Development
ChatGPT was used as a development assistant for:
- Planning the application architecture.
- Developing Streamlit application components.
- Implementing data processing using Pandas.
- Integrating SQLite for persistent storage.
- Debugging application errors.
- Improving the user interface and workflow.

### Data Analysis
Python and Pandas were used to analyze the supplied datasets.

AI assistance helped interpret:
- Outlet billing performance.
- Historical visit patterns.
- Outlet prioritization.
- Potential business opportunities.

### Gemini AI Integration

Google Gemini API was integrated into the application to provide outlet-level business intelligence.

The application prepares structured information using Python, including:
- Total billing value.
- Number of units sold.
- Average monthly billing.
- Best-performing billing month.
- Month-on-month billing growth.
- Last visit date.
- Days since the last visit.
- Recent visit information.

This information is provided to Gemini to generate business insights and recommendations for the BDM.

### AI Visit Action Tracker

The application includes an action tracker that allows BDMs to monitor recommended activities.

The tracker supports:
- Pending actions.
- In-progress actions.
- Completed actions.
- BDM remarks.
- Persistent storage using SQLite.

## 3. Human Verification and Validation

AI-generated outputs are not treated as verified business facts.

The application uses Python for numerical calculations and database operations. Gemini is used primarily to interpret the supplied information and generate recommendations.

Generated recommendations should be reviewed by the BDM before taking business decisions.

## 4. Specific AI Error Identified

During Gemini API integration, an API error occurred:

**Error:** `503 UNAVAILABLE – High demand`

The initial implementation failed when the Gemini service was temporarily unavailable.

### How it was handled

- Added retry attempts for temporary API failures.
- Introduced increasing wait times between retries.
- Added a fallback model.
- Tested the API connection independently before integrating it into the application.

This improved the application's ability to handle temporary AI service interruptions.

## 5. Limitations of AI Usage

- AI recommendations depend on the quality and completeness of the supplied data.
- Missing billing or visit information can affect the quality of recommendations.
- Gemini responses may occasionally contain inaccurate interpretations.
- AI-generated recommendations require human validation.
- AI availability depends on the external Gemini API service.

## 6. Conclusion

AI was used as a development assistant and as an integrated business intelligence component.

The final application combines conventional Python-based data processing, SQLite persistence, and Gemini-generated insights to support Business Development Managers in planning and managing outlet visits.