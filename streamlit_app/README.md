# Student Performance Analytics: Streamlit app (Part E)

An interactive app for exploring the cleaned UCI Student Performance data (Group 3, Data Visualization).

## Run it

You need Python 3.10 or newer. Keep the project folders together: the app reads `../data/processed` and `../data/raw`.

```powershell
cd streamlit_app
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. Press `Ctrl+C` in the terminal to stop it.

## Pages

| Page | What it shows |
|---|---|
| Home | Animated view of every record from G1 to G3, KPIs, project summary |
| Academic performance | Grade distributions, grade bands (click a segment for details), band flow, grade change |
| Study habits & attendance | Study time, past failures, absences, free time and activities |
| Student & family context | Parent education and jobs, support, school, sex and age |
| Lower-grade profiles | Common indicator combinations, record paths, adjustable support screen |
| Compare anything | Any factor against any outcome, two custom groups, all factors ranked |
| Findings & recommendations | Evidence, limitations and responsible use |
| Data, quality & download | Preview, CSV download, quality checks, definitions, CSV upload |

The sidebar filters apply to every page except Findings, which always uses the complete data.

## Rules the app follows

- **Same definitions as the notebook and SQL.** The Quality checks tab compares live totals with `reconciliation_checks.csv`.
- **Math and Portuguese are never added together.** Some students are in both files, and there is no student ID.
- **Small groups are marked.** Under 30 records: hollow marker or asterisk. Under 5: hidden in grouped charts.
- **Associations only.** Nothing in the app is a cause or a prediction.

## Upload your own file

Use a CSV with the same 33 columns as `student-mat.csv`. The app checks columns, categories and value ranges before it
analyses the file. The file is kept for the current session only.

## Code layout

```
app.py              page setup, navigation, shared filters
utils/data.py       loading, cleaning rules, validation, statistics
utils/charts.py     every chart, one function each
utils/ui.py         KPI cards, chart panels, sidebar filters
utils/theme.py      colours and chart style
views/              one file per page
.streamlit/         app theme
```

## Data source

P. Cortez and A. Silva (2008), [UCI dataset 320](https://archive.ics.uci.edu/dataset/320/student+performance).
