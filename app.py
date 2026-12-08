
import os
import re
from io import BytesIO

import pandas as pd
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Messy Data Cleaning Assistant",
    page_icon="🧹",
    layout="wide"
)

st.title("🧹 Messy Data Cleaning Assistant")

st.write(
    "Upload a messy CSV file, automatically clean your data, "
    "review suggestions, remove duplicates, and download reports."
)


# ==================================================
# CLEANING FUNCTIONS
# ==================================================

def clean_name(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""

    return " ".join(str(value).strip().split()).title()


def clean_email(value):
    if pd.isna(value):
        return ""

    return str(value).strip().lower()


def valid_email(value):
    if not value:
        return False

    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.match(pattern, str(value)))


def clean_phone(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""

    original = str(value).strip()
    digits = re.sub(r"\D", "", original)

    if len(digits) == 10:
        return digits

    if len(digits) == 12 and digits.startswith("91"):
        return digits[2:]

    return original


def clean_city(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""

    city = " ".join(str(value).strip().split()).title()

    city_mapping = {
        "Chenai": "Chennai",
        "Madras": "Chennai",
        "Bangalore": "Bengaluru",
        "Banglore": "Bengaluru",
        "Bombay": "Mumbai",
        "Mumabi": "Mumbai"
    }

    return city_mapping.get(city, city)


def clean_date(value):
    if pd.isna(value) or str(value).strip() == "":
        return ""

    original = str(value).strip()

    try:
        parsed_date = pd.to_datetime(
            original,
            errors="coerce",
            dayfirst=True
        )

        if pd.isna(parsed_date):
            return original

        return parsed_date.strftime("%Y-%m-%d")

    except Exception:
        return original


# ==================================================
# AUTOMATIC CLEANING
# ==================================================

def automatic_clean(df):

    cleaned = df.copy()

    cleaning_functions = {
        "full_name": clean_name,
        "email": clean_email,
        "phone": clean_phone,
        "city": clean_city,
        "signup_date": clean_date
    }

    for column, function in cleaning_functions.items():

        if column in cleaned.columns:
            cleaned[column] = cleaned[column].apply(function)

    cleaned = (
        cleaned.drop_duplicates()
        .reset_index(drop=True)
    )

    return cleaned


# ==================================================
# GENERATE CLEANING SUGGESTIONS
# ==================================================

def generate_suggestions(df):

    suggestions = []

    cleaning_functions = {
        "full_name": clean_name,
        "email": clean_email,
        "phone": clean_phone,
        "city": clean_city,
        "signup_date": clean_date
    }

    for column, function in cleaning_functions.items():

        if column not in df.columns:
            continue

        for index, old_value in df[column].items():

            new_value = function(old_value)

            if str(old_value).strip() != str(new_value).strip():

                suggestions.append({
                    "Row": index,
                    "Column": column,
                    "Original Value": old_value,
                    "Suggested Value": new_value,
                    "Approve": False
                })

    return pd.DataFrame(suggestions)


# ==================================================
# DATA QUALITY FUNCTIONS
# ==================================================

# ==================================================
# SMART DATA ANALYSIS
# ==================================================

def smart_data_analysis(df):

    findings = []

    total_rows = len(df)

    # Missing values
    for column in df.columns:

        missing = int(
            df[column]
            .replace(r"^\s*$", pd.NA, regex=True)
            .isna()
            .sum()
        )

        if missing > 0:

            findings.append({
                "Problem": f"Missing values in {column}",
                "Count": missing,
                "Recommendation": (
                    f"Review the {column} column and fill missing "
                    "values only when reliable information is available."
                ),
                "Priority": "High"
            })

    # Invalid emails
    invalid_emails = count_invalid_emails(df)

    if invalid_emails > 0:

        findings.append({
            "Problem": "Invalid email addresses",
            "Count": invalid_emails,
            "Recommendation": (
                "Check email spelling and ensure addresses follow "
                "the correct email format."
            ),
            "Priority": "High"
        })

    # Invalid phones
    invalid_phones = count_invalid_phones(df)

    if invalid_phones > 0:

        findings.append({
            "Problem": "Invalid phone numbers",
            "Count": invalid_phones,
            "Recommendation": (
                "Review phone numbers and verify their length "
                "and country code."
            ),
            "Priority": "Medium"
        })

    # Invalid dates
    invalid_dates = count_invalid_dates(df)

    if invalid_dates > 0:

        findings.append({
            "Problem": "Invalid signup dates",
            "Count": invalid_dates,
            "Recommendation": (
                "Check date values and correct invalid or "
                "unrecognized date formats."
            ),
            "Priority": "Medium"
        })

    # Duplicate records
    duplicates = duplicate_count(df)

    if duplicates > 0:

        findings.append({
            "Problem": "Duplicate records",
            "Count": duplicates,
            "Recommendation": (
                "Review duplicate rows and remove exact duplicates "
                "after confirming they are unnecessary."
            ),
            "Priority": "Medium"
        })

    return pd.DataFrame(findings)

def missing_cells(df):

    return int(
        df.replace(r"^\s*$", pd.NA, regex=True)
        .isna()
        .sum()
        .sum()
    )


def completeness_score(df):

    total_cells = df.shape[0] * df.shape[1]

    if total_cells == 0:
        return 0

    missing = missing_cells(df)

    return round(
        ((total_cells - missing) / total_cells) * 100,
        2
    )


def duplicate_count(df):
    return int(df.duplicated().sum())


def count_invalid_emails(df):

    if "email" not in df.columns:
        return 0

    emails = df["email"].astype(str).str.strip()

    return sum(
        1 for email in emails
        if email != "" and not valid_email(clean_email(email))
    )


def count_invalid_dates(df):

    if "signup_date" not in df.columns:
        return 0

    dates = df["signup_date"].astype(str).str.strip()

    invalid_count = 0

    for date in dates:

        if date == "":
            continue

        parsed_date = pd.to_datetime(
            date,
            errors="coerce",
            dayfirst=True
        )

        if pd.isna(parsed_date):
            invalid_count += 1

    return invalid_count


def count_invalid_phones(df):

    if "phone" not in df.columns:
        return 0

    invalid_count = 0

    for phone in df["phone"]:

        if pd.isna(phone) or str(phone).strip() == "":
            continue

        digits = re.sub(r"\D", "", str(phone))

        if not (
            len(digits) == 10
            or (len(digits) == 12 and digits.startswith("91"))
        ):
            invalid_count += 1

    return invalid_count


# ==================================================
# PDF REPORT GENERATION FUNCTION
# ==================================================

def create_pdf_report(
    source_name,
    original_df,
    cleaned_df,
    metrics
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "MESSY DATA CLEANING ASSISTANT",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "Final Data Cleaning Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "1. Dataset Overview",
            styles["Heading2"]
        )
    )

    overview_data = [
        ["Description", "Result"],
        ["Dataset Name", str(source_name)],
        ["Original Records", str(len(original_df))],
        ["Final Records", str(len(cleaned_df))],
        ["Total Columns", str(len(cleaned_df.columns))]
    ]

    overview_table = Table(
        overview_data,
        colWidths=[75 * mm, 85 * mm]
    )

    overview_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263c75")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    story.append(overview_table)
    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "2. Data Quality Comparison",
            styles["Heading2"]
        )
    )

    quality_data = [
        ["Metric", "Before Cleaning", "After Cleaning"],
        [
            "Missing Values",
            str(metrics["before_missing"]),
            str(metrics["after_missing"])
        ],
        [
            "Duplicate Records",
            str(metrics["before_duplicates"]),
            str(metrics["after_duplicates"])
        ],
        [
            "Invalid Emails",
            str(metrics["before_invalid_emails"]),
            str(metrics["after_invalid_emails"])
        ],
        [
            "Invalid Phones",
            str(metrics["before_invalid_phones"]),
            str(metrics["after_invalid_phones"])
        ],
        [
            "Invalid Dates",
            str(metrics["before_invalid_dates"]),
            str(metrics["after_invalid_dates"])
        ],
        [
            "Completeness Score",
            f'{metrics["before_score"]}%',
            f'{metrics["after_score"]}%'
        ]
    ]

    quality_table = Table(
        quality_data,
        colWidths=[65 * mm, 45 * mm, 45 * mm],
        repeatRows=1
    )

    quality_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263c75")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    story.append(quality_table)
    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "3. Cleaning Operations",
            styles["Heading2"]
        )
    )

    operations = [
        "Removed unnecessary spaces from names.",
        "Standardized email formatting to lowercase.",
        "Standardized valid phone numbers.",
        "Corrected recognized city spelling variations.",
        "Standardized valid dates.",
        "Removed exact duplicate records.",
        "Preserved invalid values for manual review."
    ]

    for operation in operations:

        story.append(
            Paragraph(
                "• " + operation,
                styles["BodyText"]
            )
        )

        story.append(Spacer(1, 5))

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "4. Final Summary",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            f'Records removed: {len(original_df) - len(cleaned_df)}',
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f'Final completeness score: {metrics["after_score"]}%',
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Generated by Messy Data Cleaning Assistant",
            styles["Italic"]
        )
    )

    document.build(story)

    pdf_data = buffer.getvalue()

    buffer.close()

    return pdf_data


# ==================================================
# SESSION STATE
# ==================================================

if "cleaned_df" not in st.session_state:
    st.session_state.cleaned_df = None

if "source_name" not in st.session_state:
    st.session_state.source_name = None


# ==================================================
# UPLOAD DATASET
# ==================================================

st.header("📁 Upload Your Dataset")

uploaded_file = st.file_uploader(
    "Choose a CSV file",
    type=["csv"]
)

use_sample = st.checkbox(
    "Use our sample dataset automatically"
)

df = None
source_name = None

if uploaded_file is not None:

    source_name = uploaded_file.name

    try:
        df = pd.read_csv(
            uploaded_file,
            dtype=str,
            keep_default_na=False
        )

    except Exception as error:
        st.error(f"Unable to read CSV file: {error}")

elif use_sample:

    sample_path = "data/messy_contacts.csv"

    if os.path.exists(sample_path):

        source_name = "messy_contacts.csv"

        try:
            df = pd.read_csv(
                sample_path,
                dtype=str,
                keep_default_na=False
            )

        except Exception as error:
            st.error(f"Unable to read sample dataset: {error}")

    else:
        st.error("Sample dataset not found. Check the data folder.")


# ==================================================
# RESET OLD CLEANED DATA
# ==================================================

if df is not None:

    if st.session_state.source_name != source_name:

        st.session_state.cleaned_df = None
        st.session_state.source_name = source_name


# ==================================================
# MAIN APPLICATION
# ==================================================

if df is not None:

    st.success("Dataset uploaded successfully!")

    required_columns = [
        "record_id",
        "full_name",
        "phone",
        "email",
        "city",
        "signup_date"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:

        st.error(
            "Your CSV is missing these required columns: "
            + ", ".join(missing_columns)
        )

        st.stop()

    original_df = df.copy()

    # --------------------------------------------------
    # DATASET OVERVIEW
    # --------------------------------------------------

    st.header("📊 Dataset Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Records", len(original_df))

    with col2:
        st.metric("Total Columns", len(original_df.columns))

    with col3:
        st.metric("Duplicate Rows", duplicate_count(original_df))

    st.subheader("Original Dataset")

    st.dataframe(
        original_df,
        use_container_width=True
    )

    # --------------------------------------------------
    # AUTOMATIC DATA CLEANING
    # --------------------------------------------------

    st.header("⚡ Automatic Data Cleaning")

    st.write(
        "Clean common formatting problems and remove exact "
        "duplicates with one click."
    )

    if st.button(
        "🧹 Clean All Automatically",
        type="primary",
        use_container_width=True
    ):

        st.session_state.cleaned_df = automatic_clean(original_df)

        st.success("Automatic cleaning completed!")

        st.rerun()

    if st.session_state.cleaned_df is not None:

        st.info(
            "Automatic cleaning has been applied. "
            "Review your cleaned dataset below."
        )

    # --------------------------------------------------
    # MISSING VALUES REPORT
    # --------------------------------------------------

    st.header("🔍 Missing Values Report")

    missing_report = (
        original_df.replace(r"^\s*$", pd.NA, regex=True)
        .isna()
        .sum()
        .reset_index()
    )

    missing_report.columns = [
        "Column",
        "Missing Values"
    ]

    st.dataframe(
        missing_report,
        use_container_width=True
    )

    # --------------------------------------------------
    # MANUAL CLEANING SUGGESTIONS
    # --------------------------------------------------

    st.header("🤖 Data Cleaning Suggestions")

    current_df = (
        st.session_state.cleaned_df.copy()
        if st.session_state.cleaned_df is not None
        else original_df.copy()
    )

    suggestions = generate_suggestions(current_df)

    if not suggestions.empty:

        st.write(
            "Review the suggested corrections. "
            "Tick Approve for the corrections you want to apply."
        )

        edited_suggestions = st.data_editor(
            suggestions,
            use_container_width=True,
            hide_index=True,
            disabled=[
                "Row",
                "Column",
                "Original Value",
                "Suggested Value"
            ],
            key="suggestion_editor"
        )

        if st.button("Apply Approved Corrections"):

            cleaned = current_df.copy()

            approved_count = 0

            for _, row in edited_suggestions.iterrows():

                if row["Approve"]:

                    column = row["Column"]
                    index = int(row["Row"])
                    suggested_value = row["Suggested Value"]

                    if (
                        column in cleaned.columns
                        and index in cleaned.index
                        and str(suggested_value).strip() != ""
                    ):

                        cleaned.at[index, column] = suggested_value
                        approved_count += 1

            st.session_state.cleaned_df = cleaned

            st.success(
                f"{approved_count} approved corrections applied."
            )

            st.rerun()

    else:

        st.success("No additional formatting suggestions found.")

    # --------------------------------------------------
    # DUPLICATE REMOVAL
    # --------------------------------------------------

    st.header("🧽 Duplicate Removal")

    current_df = (
        st.session_state.cleaned_df.copy()
        if st.session_state.cleaned_df is not None
        else original_df.copy()
    )

    duplicates = duplicate_count(current_df)

    st.write(
        f"Duplicate records found: **{duplicates}**"
    )

    if duplicates > 0:

        if st.button("Remove Duplicate Records"):

            st.session_state.cleaned_df = (
                current_df.drop_duplicates()
                .reset_index(drop=True)
            )

            st.success(
                f"{duplicates} duplicate records removed."
            )

            st.rerun()

    else:

        st.success("No duplicate records found.")

    # --------------------------------------------------
    # RESET DATASET
    # --------------------------------------------------

    if st.button("↩️ Reset to Original Dataset"):

        st.session_state.cleaned_df = None

        st.rerun()

    # --------------------------------------------------
    # FINAL CLEANED DATASET
    # --------------------------------------------------

    st.header("✨ Final Cleaned Dataset")

    cleaned_df = (
        st.session_state.cleaned_df.copy()
        if st.session_state.cleaned_df is not None
        else original_df.copy()
    )

    st.dataframe(
        cleaned_df,
        use_container_width=True
    )

    # --------------------------------------------------
    # BEFORE AND AFTER COMPARISON
    # --------------------------------------------------

    st.header("📈 Before and After Comparison")

    before_missing = missing_cells(original_df)
    after_missing = missing_cells(cleaned_df)

    before_duplicates = duplicate_count(original_df)
    after_duplicates = duplicate_count(cleaned_df)

    before_score = completeness_score(original_df)
    after_score = completeness_score(cleaned_df)

    before_invalid_emails = count_invalid_emails(original_df)
    after_invalid_emails = count_invalid_emails(cleaned_df)

    before_invalid_dates = count_invalid_dates(original_df)
    after_invalid_dates = count_invalid_dates(cleaned_df)

    before_invalid_phones = count_invalid_phones(original_df)
    after_invalid_phones = count_invalid_phones(cleaned_df)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Records Before", len(original_df))
        st.metric("Records After", len(cleaned_df))

    with col2:
        st.metric("Missing Values Before", before_missing)
        st.metric("Missing Values After", after_missing)

    with col3:
        st.metric("Duplicates Before", before_duplicates)
        st.metric("Duplicates After", after_duplicates)

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Invalid Emails Before", before_invalid_emails)
        st.metric("Invalid Emails After", after_invalid_emails)

    with col2:
        st.metric("Invalid Dates Before", before_invalid_dates)
        st.metric("Invalid Dates After", after_invalid_dates)

    with col3:
        st.metric("Invalid Phones Before", before_invalid_phones)
        st.metric("Invalid Phones After", after_invalid_phones)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Completeness Before",
            f"{before_score}%"
        )

    with col2:
        st.metric(
            "Completeness After",
            f"{after_score}%",
            delta=f"{after_score - before_score:.2f}%"
        )

    # --------------------------------------------------
    # DATA CLEANING HISTORY & AUDIT LOG
    # --------------------------------------------------

    st.header("📋 Data Cleaning History & Audit Log")

    if st.button("Generate Cleaning Audit Log"):

        audit_log = pd.DataFrame({
            "Cleaning Activity": [
                "Original Records",
                "Final Records",
                "Records Removed",
                "Missing Values Before",
                "Missing Values After",
                "Invalid Emails Before",
                "Invalid Emails After",
                "Invalid Phones Before",
                "Invalid Phones After",
                "Invalid Dates Before",
                "Invalid Dates After"
            ],
            "Result": [
                len(original_df),
                len(cleaned_df),
                len(original_df) - len(cleaned_df),
                before_missing,
                after_missing,
                before_invalid_emails,
                after_invalid_emails,
                before_invalid_phones,
                after_invalid_phones,
                before_invalid_dates,
                after_invalid_dates
            ]
        })

        st.dataframe(
            audit_log,
            use_container_width=True
        )

        audit_csv = audit_log.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Audit Log CSV",
            data=audit_csv,
            file_name="data_cleaning_audit_log.csv",
            mime="text/csv"
        )

        st.success("Audit log generated successfully!")

    # --------------------------------------------------
    # DOWNLOAD DATA CLEANING TEXT REPORT
    # --------------------------------------------------

    st.header("📄 Data Cleaning Report")

    report_text = f"""
MESSY DATA CLEANING ASSISTANT
DATA CLEANING REPORT
========================================

DATASET INFORMATION

Dataset Name: {source_name}
Original Records: {len(original_df)}
Final Records: {len(cleaned_df)}
Total Columns: {len(cleaned_df.columns)}

DATA QUALITY COMPARISON

Missing Values Before: {before_missing}
Missing Values After: {after_missing}

Duplicates Before: {before_duplicates}
Duplicates After: {after_duplicates}

Invalid Emails Before: {before_invalid_emails}
Invalid Emails After: {after_invalid_emails}

Invalid Dates Before: {before_invalid_dates}
Invalid Dates After: {after_invalid_dates}

Invalid Phones Before: {before_invalid_phones}
Invalid Phones After: {after_invalid_phones}

COMPLETENESS SCORE

Before Cleaning: {before_score}%
After Cleaning: {after_score}%

RECORDS REMOVED

Records Removed: {len(original_df) - len(cleaned_df)}

========================================
Report generated by Messy Data Cleaning Assistant
"""

    st.download_button(
        label="📥 Download Cleaning Report",
        data=report_text,
        file_name="data_cleaning_report.txt",
        mime="text/plain"
    )

    # --------------------------------------------------
    # PDF REPORT DOWNLOAD
    # --------------------------------------------------
    
    # --------------------------------------------------
    # SMART DATA ANALYSIS DASHBOARD
    # --------------------------------------------------

    st.header("🤖 Smart Data Analysis & Recommendations")

    st.write(
        "Automatically identify dataset problems and receive "
        "recommendations for improving data quality."
    )

    if st.button(
        "🔍 Analyze My Dataset",
        use_container_width=True
    ):

        analysis_results = smart_data_analysis(cleaned_df)

        st.session_state.analysis_results = analysis_results

        st.success("Smart data analysis completed!")

    if "analysis_results" in st.session_state:

        analysis_results = st.session_state.analysis_results

        if not analysis_results.empty:

            st.subheader("Detected Data Problems")

            st.dataframe(
                analysis_results,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Analysis Summary")

            st.metric(
                "Total Problems Identified",
                len(analysis_results)
            )

            st.metric(
                "Total Affected Entries",
                int(analysis_results["Count"].sum())
            )

            st.subheader("Recommendations")

            for _, issue in analysis_results.iterrows():

                st.write(
                    f"**{issue['Problem']}**"
                )

                st.info(issue["Recommendation"])

        else:

            st.success(
                "No problems were detected by the current validation rules."
            )

    st.header("📕 Professional PDF Report")

    st.write(
        "Generate a downloadable PDF containing your dataset "
        "overview, cleaning operations and before-and-after results."
    )

    pdf_metrics = {
        "before_missing": before_missing,
        "after_missing": after_missing,
        "before_duplicates": before_duplicates,
        "after_duplicates": after_duplicates,
        "before_invalid_emails": before_invalid_emails,
        "after_invalid_emails": after_invalid_emails,
        "before_invalid_phones": before_invalid_phones,
        "after_invalid_phones": after_invalid_phones,
        "before_invalid_dates": before_invalid_dates,
        "after_invalid_dates": after_invalid_dates,
        "before_score": before_score,
        "after_score": after_score
    }

    try:

        pdf_data = create_pdf_report(
            source_name,
            original_df,
            cleaned_df,
            pdf_metrics
        )

        st.download_button(
            label="📥 Download Professional PDF Report",
            data=pdf_data,
            file_name="messy_data_cleaning_report.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

    except Exception as error:

        st.error(f"Unable to generate PDF report: {error}")

    # --------------------------------------------------
    # QUALITY CHART
    # --------------------------------------------------

    st.header("📊 Data Quality Improvement")

    chart_data = pd.DataFrame({
        "Stage": [
            "Before Cleaning",
            "After Cleaning"
        ],
        "Completeness": [
            before_score,
            after_score
        ]
    })

    st.bar_chart(
        chart_data.set_index("Stage")
    )

    # --------------------------------------------------
    # INTERACTIVE DATA VISUALIZATION
    # --------------------------------------------------

    st.header("📊 Interactive Data Visualization")

    st.subheader("Missing Values by Column")

    missing_chart = (
        original_df.replace(r"^\s*$", pd.NA, regex=True)
        .isna()
        .sum()
        .reset_index()
    )

    missing_chart.columns = [
        "Column",
        "Missing Values"
    ]

    st.bar_chart(
        missing_chart.set_index("Column")
    )

    st.subheader("City-wise Record Distribution")

    city_chart = (
        cleaned_df["city"]
        .replace("", "Unknown")
        .value_counts()
    )

    st.bar_chart(city_chart)

    st.subheader("Invalid Data Comparison")

    invalid_chart = pd.DataFrame({
        "Data Type": ["Emails", "Phones", "Dates"],
        "Before Cleaning": [
            before_invalid_emails,
            before_invalid_phones,
            before_invalid_dates
        ],
        "After Cleaning": [
            after_invalid_emails,
            after_invalid_phones,
            after_invalid_dates
        ]
    })

    st.bar_chart(
        invalid_chart.set_index("Data Type")
    )

    # --------------------------------------------------
    # DOWNLOAD CLEANED CSV
    # --------------------------------------------------

    st.header("⬇️ Download Cleaned Dataset")

    csv_data = cleaned_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Cleaned CSV",
        data=csv_data,
        file_name="cleaned_contacts.csv",
        mime="text/csv"
    )

    st.success("Your dataset is ready!")

else:

    st.info(
        "Please upload a CSV file or select the sample dataset "
        "to start cleaning."
    )
