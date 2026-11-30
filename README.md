# Agent Misconduct and Contact Matching Dashboard

The **Agent Misconduct and Behavioral Investigation Dashboard** is an analytics solution designed for anti-fraud teams, compliance officers, and management. It identifies, prioritizes, and tracks high-risk insurance agents involved in suspicious activities—such as identity duplication or phone number sharing—by combining financial risk exposure with behavioral disciplinary records.

## 1\. Background

In insurance operations, internal fraud and compliance violations can expose companies to substantial financial and reputational risk. Traditional monitoring systems often evaluate financial exposure and disciplinary infractions separately, causing high-risk agents to slip through the radar.

This project simulates a complete data analytics workflow—from synthetic data generation using Python to advanced data modeling, DAX measure creation, and interactive Power BI visualization—to provide a unified mechanism for detecting repeat offenders and prioritizing field investigations.

## 2\. Objectives

* **Unified Risk Scoring:** Develop a custom metric that fuses financial exposure (*Sum Assured at Risk*) with disciplinary frequency.

* **Behavioral Segmentation:** Categorize infractions into distinct typologies (*Match All Attributes* vs. *Match Phone Number or Email Only*) to pinpoint systemic fraud vs. localized anomalies.

* **Actionable Investigation Workflow:** Enable seamless drill-through capabilities from high-level agency summaries down to granular policy-level details for field auditing.

* **Professional Portfolio Showcase:** Establish a clean, reproducible GitHub repository adhering to industry standards for data analysts.

## 3\. Dashboard Previews

### Page 1: Contact Matching Risk & Portfolio Overview

Provides a high-level overview of portfolio health, total leads, conversion rates, and monthly premium trends.

| Metrics Name | Definition | Formula / DAX Logic |
| :---- | :---- | :---- |
| **Total Policies** | Total overall volume of policies managed within the portfolio scope. | `DISTINCTCOUNT(pbi_fact_policy[policy_no])` |
| **Total Flagged Policies** | Total count of policies identified and flagged under potential risk or fraud indicators. | `CALCULATE(COUNTROWS(pbi_fact_policy), pbi_fact_policy[is_flagged] = 1)` |
| **Flagged Policy Ratio** | Percentage proportion of flagged policies relative to total portfolio policies. | `[Total Flagged Policies] / [Total Policies]` |
| **Sum Assured at Risk** | Total monetary value or financial exposure sum insured tied to the flagged policies. | `SUM(pbi_fact_policy[sum_assured])` |
| **High-Risk Exposure** | Percentage ratio representing high-risk financial exposure against baseline portfolio volume. | Calculated measure for tier-specific risk exposure ratio. |
| **vs Last Month (%)** | Time intelligence comparison showing percentage growth or change against the previous month. | Calculated using `DATEADD` or `SAMEPERIODLASTYEAR` / previous month filters. |
| **Monthly Fraud Spike Ratio (3-Month MA Trend)** | Tracks the 3-month moving average trend of fraud volumes against a defined organizational threshold limit to detect sudden risk spikes over time. | Calculated rolling window comparison to identify statistical fraud volume surges over time. |
| **Sum Assured at Risk by Payment Frequency** | Analyzes financial exposure distribution across different policy payment frequencies (Monthly, Annual, Half-Yearly, Quarterly). | `SUM(pbi_fact_policy[sum_assured])` grouped by `payment_frequency`. |
| **Total Flagged Policies & Flagged Agents Count by Branch** | Highlighting which branch offices accumulate the highest concentration of flagged policies and fraudulent agents. | `DISTINCTCOUNT` and `COUNTROWS` of flagged cases categorized by `agency_branch`. |
| **Total Flagged Policies by Match Category** | Illustrating the proportion of fraud typologies, separating cases into *Match All Attributes* vs. *Match Phone Number Only*. | Categorical share calculation based on `match_category` attribute. |
| **Total Flagged Policies by Policy Age Months** | The lifespan/tenure of flagged policies in months when they were flagged. | Grouping policies by active duration in months to isolate early-default vs mature policy fraud. |
| **Count of Policies by Policy Status & Match Category** | Evaluating active/in-force policies cross-referenced with their specific fraud match attributes. | Stacked breakdown combining `policy_status` and `match_category`. |

### Page 2: Agent Misconduct & Behavioral Investigation Metrics

Focuses on product breakdown, category contributions, and average premium per policy.

| Metrics Name | Definition | Formula / DAX Logic |
| :---- | :---- | :---- |
| **Flagged Agents Count** | Total number of distinct agents who have at least one flagged policy or active misconduct record. | `DISTINCTCOUNT(pbi_fact_policy[agent_id])` *(filtered by flagged status)* |
| **Repeat Offender Rate (%)** | Percentage of flagged agents who have more than one recorded disciplinary action (`disciplinary_count > 1`). | Proportion of repeat disciplinary agents over total flagged agents. |
| **Median Sum Assured per Agent** | The median value of financial exposure grouped by individual agents, avoiding outlier distortion. | `MEDIANX(VALUES(pbi_dim_agent[agent_id]), [Sum Assured at Risk])` |
| **Monthly Flagged Agents Trend by Match Category** | Track the volume of flagged agents month-by-month, broken down by their primary match classification. | Time-series aggregation using `Year-Month` stacked by `match_category`. |
| **Agent Investigation Summary Table** | Granular records for each agent, including branch, disciplinary count, record status, and financial exposure. | Tabular relational mapping between agent dimension records and aggregated risk measures. |
| **Disciplinary Impact Score** | A custom risk-weighted index combining financial exposure with disciplinary frequency (offset by \+1 to keep clean agents visible). | `(TotalDisciplinary + 1) * RiskExposure` |

### Page 3: Policy Details (Drill-through Page, available in pbix only)

* **Function:** Serves as a granular investigative workspace that allows compliance officers and field auditors to inspect individual insurance policies tied to suspicious agents, bridging high-level summaries with policy-level evidence.

* **How It Works:** It is dynamically accessed via Power BI's drill-through functionality—clicking on a specific agent or aggregated metric on the main dashboard instantly filters and loads the corresponding contract records, client identifiers, and exact match categories for rigorous field auditing.

## 4\. Data Dictionary (Model Schema)

This section documents the complete relational schema and table structures in the Power BI Data Model.

### Table 1: `pbi_fact_policy`

* **Description:** Primary fact table containing transactional policy records, issue dates, matched indicators, and sum assured values.

| Column Name | Data Type | Key / Role | Description / Business Meaning |
| :---- | :---- | :---- | :---- |
| `agent_id` | Text | Foreign Key | Relates to `pbi_dim_agent[agent_id]`. |
| `customer_id` | Text | Foreign Key | Relates to `pbi_dim_customer[customer_id]`. |
| `issue_date` | Date | Attribute | Transactional issuance date of the insurance policy. |
| `issue_year_month` | Text | Calculated Column | Year-Month string (YYYY-MM) derived for time-series modeling. |
| `match_category` | Text | Calculated Column | Typology classification (*Match All Attributes* vs. *Match Phone Number Only* vs *Match Email Only).* |
| `matching_email` | Text | Calculated Column | Flagged contact attribute matching customer vs agent email address. |
| `matching_phone_no` | Text | Calculated Column | Flagged contact attribute matching customer vs agent phone number. |
| `payment_frequency` | Text | Attribute | Billing frequency (Monthly, Annual, Half-Yearly, Quarterly). |
| `policy_age_months` | Integer | Calculated Column | Tenure/age duration of the policy measured in active months. |
| `policy_no` | Text | Primary Key | Unique identifier for each policy contract. |
| `policy_status` | Text | Attribute | Current status of the contract (e.g., Inforce, Lapsed). |
| `sum_assured` | Currency | Metric | Financial coverage volume or sum insured value. |

Table 2: pbi\_dim\_agent

* **Description:** Dimension table storing agent profile information and official disciplinary histories.

| Column Name | Data Type | Key / Role | Description / Business Meaning |
| :---- | :---- | :---- | :---- |
| `agency_branch` | Text | Attribute | Regional branch location assigned to the agent. |
| `agent_email` | Text | Attribute | Official agent email address. |
| `agent_id` | Text | Primary Key | Unique identifier for each agent. |
| `agent_name` | Text | Attribute | Full name of the agent. |
| `agent_phone` | Text | Attribute | Agent phone contact number. |
| `disciplinary_count` | Integer | Metric | Count of past formal disciplinary actions recorded against the agent. |
| `disciplinary_record` | Text | Status | Current disciplinary standing (e.g., Clean, SP1, SP2, Suspended). |

### Table 3: `pbi_dim_customer`

* **Description:** Dimension table storing client identity and contact data used for cross-matching validation.

| Column Name | Data Type | Key / Role | Description / Business Meaning |
| :---- | :---- | :---- | :---- |
| `customer_email` | Text | Attribute | Email address of the customer. |
| `customer_id` | Text | Primary Key | Unique identifier for each customer. |
| `customer_name` | Text | Attribute | Full name of the customer. |
| `customer_phone` | Text | Attribute | Contact phone number of the customer. |
| `nik` | Text | Attribute | National Identity Number (NIK) used for exact identity matching. |

### Table 4: `dim_date`

* **Description:** Standard calendar dimension table supporting time intelligence calculations.

| Column Name | Data Type | Key / Role | Description / Business Meaning |
| :---- | :---- | :---- | :---- |
| `month` | Integer | Attribute | Numeric month index (1 to 12). |
| `month_name` | Text | Attribute | Full month name (e.g., January, February). |
| `year` | Integer | Attribute | Four-digit calendar year. |
| `year_month` | Text | Key / Attribute | Combined year and month string (e.g., 2024-11) for trends. |

## 5\. DAX Measures Documentation (`01measures_table`)

All DAX calculations are centralized inside the `01measures_table` container for clean model governance.

```
-- 1. Core Portfolio & Risk Measures
Total Policies = 
DISTINCTCOUNT(pbi_fact_policy[policy_no])

Total Flagged Policies = 
CALCULATE(
    COUNTROWS(pbi_fact_policy),
    pbi_fact_policy[matching_phone] = "matched" or pbi_fact_policy[matching_email] = "matched"
)

Flagged Policy Ratio = 
VAR _TotalFlagged = [Total Flagged Policies]
VAR _TotalAllPolicies = 
    CALCULATE(
        COUNTROWS(pbi_fact_policy),
        REMOVEFILTERS(pbi_fact_policy[match_category]),
        REMOVEFILTERS(pbi_fact_policy[policy_status])
    )
RETURN
    DIVIDE(_TotalFlagged, _TotalAllPolicies, 0)

Sum Assured at Risk = 
CALCULATE(
    SUM(pbi_fact_policy[sum_assured]),
    pbi_fact_policy[matching_phone] = "matched" or pbi_fact_policy[matching_email] = "matched"
)

-- 2. Agent & Behavioral Metrics
Flagged Agents Count = 
CALCULATE(
    DISTINCTCOUNT(pbi_fact_policy[agent_id]),
    pbi_fact_policy[matching_phone] = "matched" or pbi_fact_policy[matching_email] = "matched"
)

Repeat Offender Rate (%) = 
VAR TotalAgentsWithMatching = 
    CALCULATE(
        DISTINCTCOUNT(pbi_fact_policy[agent_id]),
        pbi_fact_policy[match_category] <> "No Match"
    )
VAR RepeatOffenders = 
    CALCULATE(
        DISTINCTCOUNT(pbi_fact_policy[agent_id]),
        pbi_fact_policy[match_category] <> "No Match",
        CALCULATETABLE(
            pbi_dim_agent,
            pbi_dim_agent[disciplinary_count] > 0
        )
    )

RETURN
    DIVIDE(RepeatOffenders, TotalAgentsWithMatching, 0)

Median Sum Assured per Agent = 
MEDIANX(
    FILTER(
        VALUES(pbi_fact_policy[agent_id]),
        NOT(ISBLANK([Sum Assured at Risk]))
    ),
    [Sum Assured at Risk]
)

Disciplinary Impact Score = 
VAR TotalDisciplinary = SELECTEDVALUE(pbi_dim_agent[disciplinary_count], 0)
VAR RiskExposure = [Sum Assured at Risk]
RETURN
    (TotalDisciplinary + 1) * RiskExposure

-- 3. Time Intelligence & Trend Measures (Last Month & MoM)
Total Policies LM = 
CALCULATE(
    [Total Policies],
    DATEADD(dim_date[year_month], -1, MONTH)
)

Total Policies MoM Percent = 
DIVIDE([Total Policies] - [Total Policies LM], [Total Policies LM], 0)

Flagged Policy Ratio LM = 
CALCULATE(
    [Flagged Policy Ratio],
    DATEADD(dim_date[year_month], -1, MONTH)
)

Flagged Policy Ratio MoM Percent = 
DIVIDE([Flagged Policy Ratio] - [Flagged Policy Ratio LM], [Flagged Policy Ratio LM], 0)

Sum Assured at Risk LM = 
CALCULATE(
    [Sum Assured at Risk],
    DATEADD(dim_date[year_month], -1, MONTH)
)

Sum Assured at Risk MoM Percent = 
DIVIDE([Sum Assured at Risk] - [Sum Assured at Risk LM], [Sum Assured at Risk LM], 0)

-- 4. Fraud Threshold & Moving Average Metrics
Moving Avg Fraud Ratio (3M) = 
VAR CurrentDate = MAX(dim_date[Date])
VAR PeriodFilter = 
    DATESINPERIOD(
        dim_date[Date],
        EDATE(CurrentDate, -1),
        -3,
        MONTH
    )
RETURN
    CALCULATE(
        AVERAGEX(
            VALUES(dim_date[year_month]),
            [Flagged Policy Ratio]
        ),
        PeriodFilter
    )

Monthly Fraud Spike Ratio = 
DIVIDE([Flagged Policy Ratio], [Moving Avg Fraud Ratio (3M)], 0)

Threshold Limit = 1  -- Defined organizational risk benchmark line (100%)
```

6\. Repository Structure

```
📁 01_PowerBI_Agent_Misconduct_Investigation/
│
├── 📁 01_Assets/                 # Contains dashboard page screenshot previews (.png)
├── 📁 02_Data_Source/            
│   ├── 📁 raw_data/ # Contains processed CSV data
    ├── 📄 data_generator_compliance_analytics.py # Python script used for simulation & data generation
├── 📁 03_Workbook/            # Contains the Power BI Desktop working file (.pbix)
└── 📄 README.md                  # Project documentation (this file)
```

7\. How to Access & Explore

### 7.1. Review Visuals & UI/UX:

Open the `01_Assets/` folder to inspect high-resolution screenshots of the dashboard without needing Power BI installed.

### 7.2. Explore the Raw Data & Python Script:

Navigate to `02_Data_Source/` to review how the dataset was simulated using Python (`generate_dummy_data.py`) and check the `pbi_fact_policy.csv` source file.

### 7.3. Download and Interact with the Power BI Report:

1. Download the `Agent_Misconduct_Investigation.pbix` file from the `03_Workbook/` folder.  
2. Open it using **Power BI Desktop** to test interactive features, such as clicking on agent names or utilizing the **Drill-through** feature to examine specific policy details.

## Author & Contact

**Data Analyst / BI Specialist**

* **LinkedIn:** [linkedin.com/in/drahayu25](https://linkedin.com/in/drahayu25)  
* **Portfolio:** [github.com/rhydinar](https://github.com/rhydinar)
