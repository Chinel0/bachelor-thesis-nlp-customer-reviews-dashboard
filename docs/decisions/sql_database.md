# Decision: SQL database between the notebook and Power BI

**Status:** decided and implemented 2026-12-08.

**Decision:** the star schema is loaded into a PostgreSQL database (`customer_reviews`), and Power BI reads it from there with its built-in PostgreSQL connector. Pipeline: notebook (Python, Step 7) -> PostgreSQL -> Power BI.

## Why a database at all

Before this, Power BI imported the six star schema CSV files directly. A database between the notebook and the dashboard gives a standard BI architecture (data layer, semantic model, report), enforces the star schema with primary and foreign keys, and lets the results be queried with SQL independently of Power BI (`sql/example_queries.sql`).

## Engines tried

| Engine | Result |
|---|---|
| Azure SQL Database (student subscription) | Creation refused (region restrictions); not pursued. |
| SQL Server 2022 Express | Installed, but the database engine crashed at startup: `EXCEPTION_STACK_OVERFLOW` in the error log, setup error 0x851A001A ("Wait on the Database Engine recovery handle failed"). Retried with product updates enabled: same result. Removed. |
| SQL Server 2019 Express | Same setup error 0x851A001A. Removed. The machine runs Windows 11 build 26300, which is the most likely cause. |
| SQLite | Worked (built as an intermediate step), but Power BI needs a third-party ODBC driver whose download could not be verified (HTTPS certificate error, unsigned). Replaced by PostgreSQL. |
| PostgreSQL 17 | Works. Power BI connects natively. **Chosen.** |

## Setup

- A separate PostgreSQL 17 instance for this project, port 5433, created with the installed PostgreSQL 17 binaries (`initdb`), so the machine's existing PostgreSQL service (port 5432, credentials unknown) is not touched.
- Login role `bi_user`, database `customer_reviews`. Connection settings and the password are only in the git-ignored `.env` file in the project root.
- The instance is not a Windows service: after a restart, run `sql/start_database.bat` before refreshing Power BI or running Step 7.
- Step 7 drops and recreates the tables from `data/star_schema/*.csv` on every run (loaded with `COPY`), adds indexes and the view `v_reviews`, then rechecks thesis figures in SQL.
- Power BI: the six queries in `dashboard/customer_review_dashboard_postgres.pbix` use `PostgreSQL.Database("localhost:5433", "customer_reviews")`. The unencrypted local connection was accepted in the Power BI prompt.

## Verification

Recomputed in PostgreSQL (Step 7 output) and identical to the notebook: 204,013 reviews; mean rating 3.892; positive 61.03% and negative 13.81% of the 203,934 reviews with a sentiment label; verified 91.93%; flagged 2,041 / 6,121 / 10,201; Formulation mean rating at 5% from 4.0974 to 4.1201; largest topic Complaints & Regret with 42,331 reviews and 32.0% negative. After switching Power BI to PostgreSQL, the Overview cards showed the same values (204K, 3.892, 0.472, 61.03%, 13.81%, 25.17%, 91.93%).

## Caught during this step

- The Rating vs Text matrix included the 79 reviews without a sentiment label in its denominator, so its Total row showed 61.00% positive and 13.80% negative instead of 61.03% and 13.81%. Fixed with a visual-level filter excluding `unknown`. This is also the source of the 61.00% vs 61.03% difference between Sections 4.3 and 4.4.
- The Method and Limits page stated the data start as 4 July 2004; the first review is dated 16 July 2004. Corrected on the page.
