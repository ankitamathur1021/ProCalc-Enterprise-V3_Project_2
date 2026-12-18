# ProCalc Enterprise V3

**ProCalc Enterprise V3** is a Python/Tkinter desktop calculation suite with scientific and everyday calculators, personal finance estimates, data import, local activity history, analytics, and a report designer.

## V3 Highlights

### Analytics dashboard
- Activity KPIs: filtered record count, modules used, today's activity, and most-used module.
- Visual breakdown of calculations by module.
- Daily activity trend chart.
- Date range and module filters.

### Report Studio
- Custom report title.
- Export filtered activity to PDF, Excel, or CSV.
- PDF report can include the dashboard charts.
- Excel workbook includes a summary sheet and detailed activity sheet.
- Export an individual selected calculation from the Activity Log to PDF, Excel, or CSV.

### Existing application features
- Scientific calculator.
- BMI and age calculators, with calendar pickers for both age dates.
- Statistics calculator and CSV/Excel data import.
- Mathematical graph plotting with multiple expressions, preset dropdown, expanded math functions, and PNG export.
- Loan EMI calculator with loan-type presets, editable tenure choices, and sourced indicative starting rates.
- Unit converter.
- Compound interest, SIP, and fixed-deposit estimates.
- Currency conversion with source/target dropdowns and online reference-rate lookup.
- Local activity history, JSON backup, and restore.
- Light/dark screen mode switch in the application header.

## Module Screenshots

### Dashboard
![ProCalc Enterprise V3 Dashboard module in a dark blue desktop window. The header displays All-in-One Calculator and tabs for Dashboard, Scientific, BMI, Age, Statistics, Graph, Loan EMI, Converter, Finance, Currency, Activity Log, Data and Backup, and Insights and Reports. The Workspace Overview panel shows Saved Activities 70, Available Modules 11, and Report Exports PDF / XLSX / CSV. Below, the Professional Toolkit lists Scientific, Statistics, Graph, Loan EMI, Finance, Converter, Currency, and Activity Log with brief descriptions. The surrounding desktop is nearly black, and the organized technical interface has a subdued, understated tone.](screenshots/dashboard.png)

### Scientific
![A dark blue scientific calculator interface titled Scientific Calculator is open in the ProCalc Enterprise V3 desktop window. The header reads All-in-One Calculator, with the tabs Dashboard, Scientific, BMI, Age, Statistics, Graph, Loan EMI, Converter, Finance, Currency, Activity Log, Data and Backup, and Insights and Reports. The Scientific tab is active above a calculation display and a grid of buttons for digits, arithmetic operators, parentheses, square root, powers, sine, cosine, tangent, logarithm, natural logarithm, pi, and constants. A black side panel labeled HISTORY contains a Clear history button. The wider desktop is nearly black, giving the organized technical interface a subdued, understated tone.](screenshots/scientific.png)

### BMI
![Dark blue BMI Calculator screen in the ProCalc Enterprise V3 desktop window. The header reads All-in-One Calculator and tabs include Dashboard, Scientific, BMI, Age, Statistics, Graph, Loan EMI, Converter, Finance, Currency, Activity Log, Data and Backup, and Insights and Reports. The BMI panel asks for metric or imperial measurements, with a unit dropdown, blank Weight and Height fields, and a blue Calculate BMI button. The right side reads Your BMI, Enter your measurements to begin, and Adult BMI reference: Underweight <18.5 · Healthy 18.5–24.9 · Overweight 25–29.9 · Obesity ≥30. The wide surrounding desktop is nearly black, and the layout is clear, technical, and understated.](screenshots/bmi.png)

### Age
![Dark blue Age Calculator screen in the ProCalc Enterprise V3 desktop window. The header reads All-in-One Calculator and tabs include Dashboard, Scientific, BMI, Age, Statistics, Graph, Loan EMI, Converter, Finance, Currency, Activity Log, Data and Backup, and Insights and Reports. The active Age panel contains the fields Date of birth (YYYY-MM-DD) and Calculate age on (YYYY-MM-DD), with 2000-01-01 and 2026-12-17 entered respectively, plus a Calculate age button and the placeholder text Your age will appear here. The wider surrounding desktop is nearly black, and the layout is clear, technical, and understated.](screenshots/age.png)

### Statistics
![Statistics Calculator screen in dark blue. It shows the numbers 12, 15, 18, 18, 20, 22, 25 in the input field and an Analyze data button. The results include Count 7, Sum 130, Mean 18.571429, Median 18, Mode 18, Minimum 12, Maximum 25, Range 13, Variance Population 15.959184, Standard Deviation Population 3.9948947, Q1 15, and Q3 22. The wider desktop window is titled All-in-One Calculator and has tab navigation from Dashboard through Insights and Reports.](screenshots/statistics.png)

### Graph
![The Graph tab in ProCalc Enterprise V3 shows a blue sine curve for sin(x) plotted across a coordinate grid, with x values from minus 10 to 10 and y values from minus 1 to 1. A bright blue panel labeled Function Graph Plotter sits inside a dark blue desktop application window; the expression field shows y equals sin(x), the x minimum and maximum fields show minus 10 and 10, and controls include Plot graph, Expression preset, Add expression, and Save Graph as PNG. The wider screen remains dark and subdued, with the All-in-One Calculator header, tab navigation for Dashboard through Insights and Reports, and a faint desktop background. The interface is clear, technical, and understated.](screenshots/graph.png)

### Loan EMI
![Dark blue Loan EMI Calculator interface inside the ProCalc Enterprise V3 desktop window. The header reads All-in-One Calculator and tabs include Dashboard, Scientific, BMI, Age, Statistics, Graph, Loan EMI, Converter, Finance, Currency, Activity Log, Data and Backup, and Insights and Reports. The Loan EMI panel shows Loan amount rupee 1000000, Loan type Home Loan, Annual interest 7.10 percent, and Tenure years 5. A View rate source link appears below indicative starting-rate text that notes rates updated October 2025 and asks users to verify rates with lenders. The Calculate EMI button sits above the results: Monthly EMI rupee 19848.41, Total interest rupee 190904.76, Total payment rupee 1190904.76, and Principal amount rupee 1000000.00. The layout is framed by a dark desktop surrounding area.](screenshots/loan-emi.png)

### Converter
![Unit Converter screen of ProCalc Enterprise V3, showing a length conversion form with Category Length, Value 1, From unit Millimeter, To unit Centimeter, and a Convert button; the right side displays the result placeholder Converted result will appear here. The dark blue application window includes the All-in-One Calculator header, tab navigation, and a darker blue empty background area to the right.](screenshots/converter.png)

### Finance
![Dark blue ProCalc Enterprise V3 desktop window showing the Advanced Finance Calculator, with the All-in-One Calculator header, a tabbed navigation bar, and the desktop application filling the surrounding screen. The form contains fields labeled Initial investment (₹), Annual return / interest (%), Period (years), and Monthly SIP (₹), with a Calculate finance estimates button. A thin progress line appears below COMPOUND VALUE (ANNUAL), and SIP FUTURE VALUE is shown beneath it.](screenshots/finance.png)

### Currency
![Dark blue ProCalc Enterprise V3 Currency Converter screen with Amount 100, From currency code USD, To currency code INR, and reference rate 83.5. The screen shows the Fetch latest rate and Convert currency buttons, a read-only rate field, a converted amount placeholder reading Converted amount will appear here, and footer text noting that reference rates are sourced from Frankfurter and that users should verify current rates before business use.](screenshots/currency.png)

### Activity Log
![ProCalc Enterprise V3 desktop app in dark mode with the Activity Log tab selected. The page heading is Saved Activity Log, with the note Calculations are stored locally on this computer in your user profile. A large table has columns DATE / TIME, MODULE, INPUT / DETAILS, and RESULT, and lists recent Loan EMI, Statistics, Scientific, Finance, and Currency calculations. Visible results include an EMI of ₹19,848.41 for a ₹1,000,000 loan at 7.10% over 5 years, a Statistics mean of 18.571429, and currency conversion amounts. Refresh and Clear saved log buttons are below the table. The application header and calculator navigation tabs surround the log in a wide desktop window; the interface is organized and utilitarian.](screenshots/activity-log.png)

### Data & Backup
![Dark blue ProCalc Enterprise V3 Data Center and Export Hub screen inside a desktop window against a nearly black surrounding desktop. The tabbed All-in-One Calculator header remains visible above, including Data and Backup as the active tab. The panel heading reads Data Center and Export Hub, with the subtitle Import datasets, export analysis results, backup your history and save graph images. Three sections follow: Import Dataset, describing Load a CSV or Excel column into the Statistics module, with an Import CSV/Excel button; Export Statistics, describing Save the current statistics input and calculated metrics to CSV, Excel, or PDF, with an Export Statistics button; and Backup and Restore, describing Create a portable JSON backup of your saved calculation activity, with Backup Activity and Restore Activity buttons. Beneath them, a Graph Export heading is visible, while no graph export controls appear below it.](screenshots/data-backup.png)

### Insights & Reports
![The Insights & Reports screen of ProCalc Enterprise V3 in dark mode, set inside a desktop window against a nearly black background. The active header tab is Insights & Reports, and the panel heading reads Analytics & Report Studio. Below it are date filters for 2025-12-01 and 2025-12-17, a Module dropdown showing All modules, and an Apply Filters button. KPI cards show 70 filtered records, 8 modules used, 68 records for todays activity, and Loan EMI as the most-used module. The lower area contains two charts labeled Activity Trend and Module Breakdown, while a Report Designer panel on the right provides a report title field reading ProCalc Calculation Activity Report, an unchecked Include charts in PDF report option, Export PDF Report and Export Excel Workbook buttons, and text describing filtered-record export formats.](screenshots/insights-reports.png)

## Technology

- Python 3
- Tkinter / ttk
- Matplotlib and NumPy for charts and graphing
- OpenPyXL for Excel import/export
- ReportLab for PDF reports
- CSV and JSON for data interchange and local history

## Requirements

Python 3.9 or later is recommended. Tkinter is included with most standard Python installations; some Linux distributions package it separately.

Install Python dependencies (ReportLab is capped below 5.0 for Python 3.9 compatibility):

```bash
python -m pip install -r requirements.txt
```

## Run

```bash
python pro_calc_enterprise_v3.py
```

## Using the V3 Report Studio

1. Open **Insights & Reports**.
2. Enter a start and end date using `YYYY-MM-DD`, or leave either blank.
3. Select a module or choose **All modules**.
4. Click **Apply Filters** to update the KPIs and charts.
5. Enter a report title and choose PDF, Excel, or CSV export.
6. For an individual calculation report, open **Activity Log**, select a record, return to **Insights & Reports**, and click **Export Selected Calculation**.

## Data Import and Export

- Use **Data & Backup** to import numeric CSV/Excel data into Statistics.
- Use **Export Statistics** to save the statistics summary and source values.
- Use **Backup Activity** and **Restore Activity** for JSON history backups.
- Plot a graph and use **Save Graph as PNG** to export it.

## Local Storage and Privacy

Activity history is stored on the local computer at:

```text
~/.procalc_suite/activity_log.json
```

No cloud account is required for local calculations, history, or report exports. Avoid putting confidential information in reports that will be shared.

## Notes and Limitations

- Currency conversion displays the fetched reference rate in a read-only field.
- The currency converter can fetch Frankfurter's latest published reference rate. Rates may not be real-time trading quotes; the source date is shown with each fetched rate.
- Loan interest presets are indicative starting rates, not live or personalized offers. Their source update dates are shown in the app; verify current eligibility and pricing with the lender.
- Loan rate references: [Home](https://www.bankbazaar.com/home-loan-interest-rate.html), [Personal](https://www.bankbazaar.com/personal-loan-interest-rate.html), [Car](https://www.bankbazaar.com/car-loan-interest-rate.html), and [Education](https://www.bankbazaar.com/education-loan-interest-rate.html).
- EMI, SIP, compound-interest, and fixed-deposit outputs are estimates, not guaranteed financial outcomes.
- Charts require Matplotlib. Excel functionality requires OpenPyXL. PDF report generation requires ReportLab.
- The app stores up to 500 recent activity records in its local activity log.
- The source file has been syntax-validated. Run the desktop GUI on your operating system to complete environment-specific testing.

## Suggested Folder Structure

```text
ProCalc-Enterprise-V3/
├── pro_calc_enterprise_v3.py
├── README.md
├── requirements.txt
└── Project_Presentation.pptx   # optional supporting presentation
```

## Future Improvements

- Automated unit and UI tests.
- Installer builds for Windows, macOS, and Linux.
- More advanced filtering and report scheduling.
- Live exchange-rate provider integration.
- Configurable dashboard widgets and report templates.

---

**Project:** ProCalc Enterprise V3  
**Language:** Python  
**Desktop UI:** Tkinter
