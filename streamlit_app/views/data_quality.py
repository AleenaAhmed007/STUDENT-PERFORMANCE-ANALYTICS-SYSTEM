import io

import pandas as pd
import streamlit as st

from utils import data as D, ui

df, full = ui.current()
uploaded = "uploaded" in st.session_state
ui.header("Data, quality & download", "See the records, check that they can be trusted, and take the filtered data with you.")

preview, quality, dictionary, upload = st.tabs(["Preview & download", "Quality checks", "Definitions", "Upload your own"])
HELPERS = ["absence_group"]     # created only for charts

with preview:
    ui.guard(df)
    export = df.drop(columns=HELPERS)
    core = ["record_id", "subject", "school_name", "age_group", "studytime_label", "failures", "absences", "G1", "G2", "G3", "grade_band"]
    c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
    cols = c1.multiselect("Columns to preview", list(export.columns), default=core)
    c2.download_button("Download CSV", export.to_csv(index=False).encode("utf-8"), "student_records_filtered.csv", "text/csv",
                       icon=":material/download:", type="primary", width="stretch")
    st.dataframe(export[cols or core], hide_index=True, width="stretch", height=420, column_config={
        g: st.column_config.ProgressColumn(g, min_value=0, max_value=20, format="%d") for g in ["G1", "G2", "G3"]})
    st.caption(f"{len(export):,} records and {export.shape[1]} columns match the sidebar filters. The download holds all columns.")
    with st.expander("Summary statistics"):
        for s in ui.subjects_in(df):
            st.markdown(f"**{s}**")
            st.dataframe(df.loc[df.subject == s, ["age", "failures", "absences", "G1", "G2", "G3", "grade_change"]]
                         .describe().T.round(2), width="stretch")

with quality:
    st.markdown("**Raw files, checked against the official data dictionary**")
    report = pd.DataFrame([{"Subject": s, "File": D.RAW_FILES[s], **D.quality_report(D.load_raw(s))} for s in D.SUBJECTS])
    st.dataframe(report, hide_index=True, width="stretch")
    problems = int(report[["Missing values", "Duplicate rows", "Unknown categories", "Out-of-range values"]].to_numpy().sum())
    (st.success if problems == 0 else st.warning)(
        "No missing values, duplicate rows, unknown categories or out-of-range values were found." if problems == 0
        else f"{problems} problem(s) were found in the raw files.")

    st.markdown("**Does the app match Python and SQL?**")
    ref = D.load_table("reconciliation_checks.csv").set_index("subject")
    clean = D.load_clean()
    rows = []
    for s in D.SUBJECTS:
        part = clean[clean.subject == s]
        live = {**D.kpis(part), "zero_final_n": part.zero_final.sum(), "support_screen_n": D.screen(part).sum()}
        for key, value in live.items():
            rows.append({"Subject": s, "Metric": key, "App": round(float(value), 4), "Notebook reference": round(float(ref.loc[s, key]), 4),
                         "Match": abs(float(value) - ref.loc[s, key]) < 0.0001})
    checks = pd.DataFrame(rows)
    st.dataframe(checks, hide_index=True, width="stretch")
    ok = int(checks["Match"].sum())
    (st.success if ok == len(checks) else st.error)(f"{ok} of {len(checks)} totals match `reconciliation_checks.csv`.")

    st.markdown("""**Cleaning rules**
1. The raw files are only read, never changed.
2. Every record is kept, because none is invalid. Extreme absences and final grades of 0 are real values, so they are flagged and not removed.
3. New columns are added: record ID, grade band, age group, highest parent education, study-time label, grade change and flags.
4. School names are joined from a small lookup table.
5. Math and Portuguese stay separate, because there is no student ID to match people reliably.""")

with dictionary:
    st.markdown("**Metrics**, shared by Python, SQL, Power BI and this app")
    st.dataframe(D.load_table("metric_dictionary.csv"), hide_index=True, width="stretch")
    st.markdown("**Grade bands**")
    st.dataframe(pd.DataFrame({"Band": D.BANDS, "Final grade (G3)": ["0-9", "10-11", "12-13", "14-15", "16-20"]}), hide_index=True)
    st.markdown("**Fields you can compare by**")
    st.dataframe(pd.DataFrame([{"Field": k, "Meaning": v[0], "Values": ", ".join(map(str, v[1].values()))} for k, v in D.FACTORS.items()]),
                 hide_index=True, width="stretch")

with upload:
    st.markdown("Analyse another file with the same 33 columns as the UCI data. Commas or semicolons both work. "
                "The file is checked first, stays in this session and is not saved.")
    template = io.StringIO()
    D.load_raw("Math").head(3).to_csv(template, index=False)
    st.download_button("Download a 3-row example", template.getvalue(), "upload_example.csv", "text/csv", icon=":material/description:")
    subject = st.segmented_control("This file is for", D.SUBJECTS, default="Math", required=True)
    file = st.file_uploader("CSV file", type="csv")
    if file is not None:
        try:
            table = pd.read_csv(file, sep=None, engine="python")
        except Exception:
            st.error("This file could not be read as a CSV. Save it as a comma or semicolon separated text file and try again.")
        else:
            problems = D.validate_upload(table)
            if problems:
                st.error("The file cannot be analysed yet. Fix these points and upload it again:\n\n" + "\n".join(f"- {p}" for p in problems[:12]))
            else:
                st.success(f"All checks passed: {len(table):,} records.")
                if st.button("Use this file in the app", type="primary"):
                    st.session_state["uploaded"] = D.prepare_upload(table, subject)
                    st.rerun()
    if uploaded and st.button("Switch back to the project data"):
        del st.session_state["uploaded"]
        st.rerun()
