# **Product Requirements Document (PRD)**

**Status:** Finalized & Expanded | **Last Updated:** \[Date\]

## **1\. Problem Statement**

Core Problem: Individuals need a way to track income and expenditure to plan their finances, but existing tools are often too complex, "noisy," or bloated with unnecessary features.  
The "Why Now": This is a personal initiative to build a tool that strictly adheres to a "simple and plain" philosophy, potentially for public release later.

## **2\. Goals & Objectives**

### **2.1 Basic Goals (MVP \- Phase 1\)**

1. **Primary Goal (Cash Flow):** Provide a frictionless way to log and view Income vs. Expenditure to understand monthly cash flow.  
2. **Financial Analysis:** Allow users to enter income/expense items to generate monthly, quarterly, and yearly financial analyses and perform simple trend analyses.  
3. **Target Tracking:** Calculate how much the user is within or exceeding their pre-set annual or monthly targets.  
4. **Design Constraint:** "Simple and Plain" — The UI must prioritize speed of entry and visual clarity.

### **2.2 Advanced Goals (Phase 3+)**

1. **Forecasting:** Implement basic forecasting schemes for future income/expenses.  
2. **Inflation Adjustment:** Compare multiple years of data adjusted for inflation.  
3. **Investment Integration:** Connect to investment applications for portfolio tracking.

## **3\. Target Audience**

* **Platform:** Web-based application (Desktop focus).  
* **Primary Persona:** "The Minimalist," evolving into "The Analyst." Values speed and keyboard-first entry.  
* **User Context:** Single-user, private, local-first.

## **4\. Success Metrics (KPIs)**

* **Input Efficiency:** \< 10s for new, \< 5s for recurring.  
* **Engagement:** Daily logging.  
* **Performance:** Instant load (TTI \< 500ms).

## **5\. Features & Requirements**

### **5.1 Database Schema (Basic & Advanced)**

| Table Name | Field | Data Type | Notes |
| :---- | :---- | :---- | :---- |
| **Transactions** | ID | Integer (PK) | Unique Identifier. |
| **Transactions** | Transaction Date | Date (YYYY-MM-DD) | Defaults to Today. |
| **Transactions** | Payment / Collection | String | Description/Title. |
| **Transactions** | Location | String | Where the transaction happened. |
| **Transactions** | Amount | Integer | **MANDATORY:** Stored in lowest currency unit (e.g., cents). |
| **Transactions** | Type | String | Enum: Income, Expense. |
| **Transactions** | Method | String | e.g., Cash, Credit Card, Bank Transfer. |
| **Transactions** | Completed | Boolean | True \= Actual, False \= Planned/Pending. |
| **Targets** | Date | Date (YYYY-MM or YYYY) | Defines the period for the target. If month is not entered (YYYY), the target applies for the whole year. |
| **Targets** | Target | Integer | Target amount (e.g., maximum spending, minimum saving). |

### **5.2 Core Functionality (The Minimalist)**

* **CRUD Actions:** User can Create, Read, Update (Inline Editing), and Delete transactions.  
* **Smart Input:** Categories and Transaction Methods allow free-text entry but offer autocomplete based on historical data.  
* **Recurring Transaction Logic:** Allow setting a period (e.g., Monthly, Weekly) for items to be automatically entered for future periods (as **Pending** transactions).  
* **Target Calculation:** Calculate and display the variance between actual income/expense and the pre-set monthly/annual targets.

### **5.3 Financial Summaries & Analysis (The Analyst)**

* **Financial Summaries:**  
  * **Actual Balance:** Sum of all *Completed* Income \- Sum of all *Completed* Expenditures.  
  * **Projected Balance:** Actual Balance \+ (Pending Income \- Pending Expenditures).  
  * **Financial Statements:** Generate simple income and expense statements.  
* **Data Visualization Screen (Phase 3):**  
  * Time-series line chart based on dates.  
  * Bar chart showing net profit/loss.  
  * Income and expense visualization by categories using bar plots.  
  * Linear trend analysis on historical data.

### **5.4 Advanced Analytics (Phase 3+)**

* **Forecasting:** Detailed income and expense forecast displayed in a Tableau-style table.  
* **Inflation Data:** Fetch and display live inflation data for context.  
* **Adjusted Comparison:** Compare multi-year data adjusted using fetched inflation rates.  
* **Investment Hook:** Direct transfer of items marked as “investment” to a defined external investment application.  
  * **Prompt:** Display a historical prompt like: “On \[date\], you had \[amount\] invested. Please enter details for this investment.”

## **6\. User Flows & UX**

### **6.1 The Dashboard (Home Screen)**

* **Default View:** A clean table showing the **Current Month's** transactions.  
* **Header Stats:** Display two distinct numbers: **Current Cash** (Actual Balance) and **End-of-Month Projection** (Projected Balance).  
* **Visual Hierarchy:** Pending Transactions are grayed out. Negative numbers are red.

### **6.2 Primary Screens**

* **Income and Expense Entry Screen (Dashboard Input):** Focused input for new entries. Includes the recurring period setting option.  
* **Annual or Monthly Target Setting Screen:** Allows users to define monthly and/or annual targets (stored in the Targets Table).  
* **Monthly Cash Flow Table:** Shows breakdown by item. Must allow category filtering and have an Export option.  
* **Yearly Cash Flow Table:** Shows breakdown by month (no item-level detail). Must allow category filtering and have an Export option.

### **6.3 Editing Flow (Spreadsheet Style)**

* **Inline Editing:** User clicks a cell to enable editing.  
* **Save Action:** Pressing Enter or clicking away saves the change immediately.

## **7\. Technical Constraints**

### **7.1 Stack & Hosting**

* **Stack:** Python (Flask or Streamlit) Backend \+ HTML/Tailwind CSS Frontend.  
* **Design Principle:** **Everything must be modular and dynamic; no fixed variables.**  
* **Storage:** Local SQLite Database (satisfies "local folder" requirement).  
* **Hosting:** Localhost (Offline). Not accessible to outside network initially.  
* **Deployment (CRITICAL):** The application must be packaged into a standalone, single-file executable binary (using tools like PyInstaller or similar) for Mac and Windows to meet the "direct use without knowing any coding" requirement.
* **Styling:** "Clean and Plain" using Tailwind CSS utility classes.

### **7.2 Dependencies**

* **Core:** Python Environment, SQLite, Libraries for CSV/Excel handling (e.g., Pandas).  
* **Packaging:** PyInstaller, Nuitka, or similar for creating executables.
* **Phase 3+:** External API for **live inflation data**.  
* **Phase 3+:** API/Method for connecting to the **investment application**.  
* **Phase 4 (Synchronization):** Integration with the **Google Drive API** for automated export/sync of Excel/CSV files.

## **8\. Launch Strategy**

### **Phase 1: The "Clean Slate" MVP (Weekend Build)**

* **Goal:** Establish the habit of daily logging and recurring Packaging: PyInstaller, Nuitka, or similar for creating executables.
* **Scope:** Manual Transaction Entry (including recurring), Monthly List View, Target Setting Screen, SQLite Storage, and "Projected Balance" Logic. Includes packaging the Python application into a single executable for distribution.
* **Exclusions:** No Charts, No Excel Import (Start fresh data), No Excel/CSV Export, No Advanced Analysis.  
* **Testing:** Manual verification of calculations against a calculator/Excel.

### **Phase 2: The "Migration" Update**

* **Goal:** Consolidate historical data and ensure backup capability.  
* **Scope:** Add "Import from Excel" script/feature to ingest the user's backlog of data. Add "Export to Excel/CSV" feature.

### **Phase 3: The "Analyst" Update**

* **Goal:** Insight generation and fulfilling advanced analysis requirements (excluding external APIs).  
* **Scope:** Add "Reports" tab with Charts and Visualizations. Implement Forecasting and Adjusted Comparison logic.

### **Phase 4: The "Synchronization" Update**

* **Goal:** Data safety and portability.  
* **Scope:** Implement the automated creation of Excel/CSV files from the DB and periodic upload to Google Drive. Implement external API calls (Inflation, Investment Hook).

## **9\. Risks & Mitigations**

| Risk | Impact | Mitigation |
| :---- | :---- | :---- |
| **Calculation Errors** (Floating Point) | Incorrect financial balances, loss of trust. | **MANDATORY:** Store all monetary values as **Integers** (cents/lowest denomination) in the SQLite database to avoid floating-point math issues. |
| **Data Corruption/Loss** (Local DB) | Complete loss of all financial history. | **Phase 1 (MVP):** Rely on **Manual Backups** (user copying the .db file). **Phase 4:** Implement **Automated Google Drive Sync** to periodically export and upload Excel/CSV backups. |
| **Feature Creep** | Loss of "Simple & Plain" design constraint, lower engagement. | **MANDATORY:** Enforce a **"Zero Clutter"** rule. All complex features (Charts, Import, Export, Settings) must be on dedicated, separate screens and not interfere with the primary Dashboard/Input view. |
| **API Integration Failure** (Inflation/Investment) | Inability to deliver advanced features (5.4). | **Mitigation:** Treat API features as Phase 4/Optional. Provide manual input fields for inflation data as a fallback if the API connection is unreliable. |

