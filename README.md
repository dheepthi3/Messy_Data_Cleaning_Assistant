# 🧹 Messy Data Cleaning Assistant

A Python-based web application built with **Streamlit** and **Pandas** to clean messy datasets, detect data quality issues, and generate downloadable cleaning reports.

## 🚀 Features

- **Upload Dataset:** Upload CSV files for cleaning.
- **Automatic Data Cleaning:** Standardize names, emails, phone numbers, cities, and dates.
- **Manual Corrections:** Review suggested corrections before applying them.
- **Duplicate Removal:** Identify and remove duplicate records.
- **Data Quality Analysis:** Detect missing values and invalid data.
- **Smart Data Analysis:** Generate rule-based insights and cleaning recommendations.
- **Data Visualization:** View charts for missing values, city distribution, and invalid data.
- **Audit Log:** Track cleaning activities.
- **PDF Report:** Download a data cleaning report.
- **CSV Export:** Download the cleaned dataset.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- ReportLab
- Matplotlib / Streamlit charts

## 📁 Project Structure

```text
Messy_Data_Cleaning_Assistant/
│
├── app.py
├── generate_data.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── messy_contacts.csv
│
└── prompts/
    └── prompts.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd Messy_Data_Cleaning_Assistant
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment (Windows)

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

## 📊 Sample Dataset

The project includes a sample messy contacts dataset containing:

- Missing values
- Duplicate records
- Invalid email addresses
- Inconsistent phone number formats
- Different city spellings
- Inconsistent date formats

## 🎯 Project Objective

The objective is to simplify the data cleaning process by providing an interactive application that helps users identify, correct, analyze, and export messy datasets.

## 👩‍💻 Developed As

A college project demonstrating Python programming, data preprocessing, data quality analysis, and interactive dashboard development.

## 📌 Future Enhancements

- Integration with a generative AI model for advanced cleaning suggestions.
- Support for Excel and additional file formats.
- More advanced data validation techniques.
- Customizable cleaning rules.

---

**Note:** Smart Data Analysis currently uses predefined Python rules and does not require an external AI API.
## 📸 Application Screenshot

![Messy Data Cleaning Assistant Dashboard](screenshots/dashboard.png)

## 📸 Project Screenshots

### 1. Dashboard
![Dashboard](screenshots/01-dashboard.png)

### 2. Data Upload
![Data Upload](screenshots/02-data-upload.png)

### 3. Automatic Data Cleaning
![Automatic Cleaning](screenshots/03-data-cleaning.png)

### 4. Manual Corrections
![Manual Corrections](screenshots/04-manual-corrections.png)

### 5. Data Quality Analysis
![Data Quality](screenshots/05-data-quality.png)

### 6. Data Visualization
![Data Visualization](screenshots/06-visualizations.png)

### 7. Audit Log
![Audit Log](screenshots/07-audit-log.png)

### 8. PDF Report
![PDF Report](screenshots/08-pdf-report.png)

### 9. Download Cleaned Dataset
![Download Dataset](screenshots/09-download.png)