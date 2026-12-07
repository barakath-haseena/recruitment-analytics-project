# Recruitment Funnel Analytics

![Dashboard](screenshots/Recruitment%20Analysis%201.png)
> **All data in this project is simulated.** It was generated with `data/raw/generate_recruitment_data.py` for practice. Patterns in the results come from how the data was generated, not from real hiring.

## Project summary
An end-to-end analytics project that follows a hiring funnel from raw data to a dashboard: cleaning in Python, KPIs in SQL, and a Power BI dashboard. It covers the metrics a talent analytics team tracks, such as time-to-hire, funnel conversion, source effectiveness and offer acceptance.

## Tools
- **Python (Pandas):** data cleaning
- **SQL (SQLite):** KPI calculations
- **Power BI (DAX):** dashboard and measures

## Data
Two simulated tables:
- `candidates`: 2,730 raw rows (2,690 after cleaning), one row per candidate, with stage dates, source, recruiter, final status and withdrawal reason
- `requisitions`: 160 job requisitions, with approval date, role, position type and status (filled or cancelled)

The raw data was deliberately messy, so the cleaning step had real work to do.

## Method
1. **Cleaned** the data in Pandas:
   - removed 40 duplicate candidate IDs (35 exact copies and 5 with slightly different values)
   - standardised inconsistent source labels (for example `linkedin`, `LINKEDIN`, `Linkedin`)
   - labelled 35 missing sources as "Unknown"
   - converted dates stored in two formats into one date type
2. **Calculated KPIs in SQL** (see `sql/kpi_queries.sql`).
3. **Built a Power BI dashboard** with DAX measures, a funnel chart, source and withdrawal charts, and filters for source and job role.

## KPI definitions
| KPI | Definition |
|---|---|
| Time-to-hire | Days from application to offer accepted, hired candidates only |
| Time-to-fill | Days from requisition approval to offer accepted |
| Funnel conversion | Candidates reaching a stage divided by candidates at the previous stage |
| SBA (submission to business acceptance) | Candidates accepted by the hiring manager divided by candidates submitted to the manager |
| Offer acceptance rate | Offers accepted divided by offers made |
| Hire rate by source | Hires divided by applicants, for each source |
| Requisition cancellation rate | Cancelled requisitions divided by all requisitions worked on |

Time-to-hire ends at **offer acceptance**, not the joining date, because the gap between acceptance and joining is mostly the candidate's notice period and not recruiting speed.

## Results
| KPI | Value |
|---|---|
| Applicants | 2,690 |
| Hires | 137 |
| Hire rate | 5.09% |
| Time-to-hire | 21.58 days |
| Time-to-fill | 42.25 days |
| SBA | 75.93% |
| Offer acceptance rate | 72.11% |
| Requisition cancellation rate | 14.37% (23 of 160) |

## Findings
1. **Referrals convert best.** Referral has the highest hire rate among the main sources (9.22%). Job portals bring the most applicants (780) but convert at only 1.28%.
2. **The biggest drop after the application stage is interview to offer.** Only 29.69% of interviewed candidates (190 of 640) receive an offer.
3. **Offers are lost to competing offers and pay.** Of 187 withdrawals, the top reasons are "accepted another offer" (46) and "salary too low" (39).
4. **Hiring is reasonably fast after a candidate applies.** Time-to-hire is 21.58 days, while time-to-fill is 42.25 days, so roles wait about three weeks before the eventual hire applies.
5. **About 1 in 7 requisitions was cancelled**, so recruiter effort went into roles that never closed.

## Recommendations
1. Shift sourcing effort toward referrals and review the value of job portals.
2. Review offer packages and the speed of the offer step, since competing offers and pay drive many withdrawals.
3. Investigate why interview-to-offer conversion is low, for example unclear role requirements or inconsistent interview scoring.

## Limitations
- The data is simulated, so findings illustrate the method and do not describe real hiring behaviour.
- It covers one fiscal year and has no cost, quality-of-hire or retention data, so cost per hire and first-year quality could not be calculated.
- Cancelled requisitions are included in candidate counts but cannot produce hires.

## Dashboard with a filter applied
![Dashboard with Referral filter applied](screenshots/Recruitment%20Analysis%202%20%28Slicer%20Selection%29.png)

Filters for source and job role update every card and chart. The view above shows the Referral source selected.

## Repository structure
- `powerbi/recruitment_dashboard.pbix`: Power BI dashboard (open in Power BI Desktop)
- `screenshots/Recruitment Analysis 1.png`: Full Power BI dashboard.
- `screenshots/Recruitment Analysis 2 (Slicer Selection).png`: Dashboard with Referral filter applied.
- `sql/kpi_queries.sql`: all KPI queries
- `data/raw/candidates.csv` and `data/raw/requisitions.csv`: original simulated data
- `data/raw/generate_recruitment_data.py`: script that generated the data
- `data/processed/candidates_clean.csv`: cleaned candidates used in the dashboard
- `google_colab.ipynb`: cleaning and SQL setup (Colab notebook)

## How to reproduce
1. Run `data/raw/generate_recruitment_data.py` to create the raw CSVs, or use the ones provided.
2. Run the notebook to clean the data and build the SQLite tables.
3. Run the queries in `sql/kpi_queries.sql`.
4. Open the `.pbix` file in Power BI Desktop. If the data source path has moved, use Transform data, then Data source settings, then Change source.
