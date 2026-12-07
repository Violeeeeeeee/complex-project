# GadgetBox Analytics

End-to-end analytics solution for the fictional online electronics store **GadgetBox**:
from source data to management dashboards. Course project, run in SCRUM with MoSCoW prioritisation.

## Business context

GadgetBox sells small electronics online (own store and marketplaces). Management needs to know which
products and channels are really profitable after delivery, returns and advertising, and how to reduce
stockouts and overstock. This project delivers the data warehouse, KPIs and reports for that.

## Team

| Name | Role | Main areas |
|---|---|---|
| Anton Krykhta | Product Owner | Requirements, architecture |
| Abdullayev Dinmukhammed | Developer / Scrum Master (rotating) | ETL/ELT (4), Warehouse and SQL (5) |
| [name] | Developer / Scrum Master (rotating) | [areas] |
| [name] | Developer / Scrum Master (rotating) | [areas] |

## Technology stack (planned, to be confirmed in ADRs)

| Layer | Technology |
|---|---|
| Synthetic data and ETL | Python (managed with uv) |
| Warehouse | PostgreSQL in Docker |
| BI | Power BI (PBIP/TMDL text format) |
| Tests | pytest, SQL reconciliation scripts |
| Project management | GitHub Projects |

## Repository structure

| Folder | Content |
|---|---|
| `docs/analysis` | Stakeholder map, interviews, requirements catalog, traceability |
| `docs/architecture` | C4 diagrams, ERD, data lineage, ADRs, data and KPI dictionary |
| `docs/scrum` | Team Agreement, DoR/DoD, sprint notes, retrospectives, metrics |
| `src` | Data generator and ETL code |
| `sql` | DDL and transformation scripts |
| `tests` | Data-quality and code tests |
| `configs` | Configuration (channels, categories, warehouses) |
| `infrastructure` | Docker and environment setup |
| `data` | Generated data (not committed) |
| `reports` | BI model and report files |
| `docs/adr` | Architecture decision records |
| `docs/diagrams` | C4 diagrams, ERD, data lineage |
| `docs/dictionary.md` | Data and KPI dictionary |

## Quick start

> Goal: rebuild the environment from scratch in under 2 hours (NFR-05).

Prerequisites: Git, Python 3.12+, [uv](https://docs.astral.sh/uv/), Docker Desktop (running).

### 1. Get the code

    git clone https://github.com/Violeeeeeeee/complex-project.git
    cd complex-project
    uv sync

### 2. Create your local settings

Copy the example file and set your own password. `.env` is not committed to Git.

    cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env

### 3. Start the warehouse (PostgreSQL 16 in Docker)

    docker compose -f infrastructure/docker-compose.yml --env-file .env up -d

On the first start the SQL files in `sql/init/` run automatically and create the
schemas `staging`, `core` and `mart`, the load log, the reject log and the staging tables for orders.

### 4. Check that it works

    docker exec -i gadgetbox-warehouse psql -U gadgetbox -d gadgetbox < sql/check_environment.sql

Expected: three schemas (`core`, `mart`, `staging`) and five tables in `staging`
(`load_log`, `raw_customers`, `raw_order_lines`, `raw_orders`, `reject_log`).
On Windows PowerShell use: `Get-Content sql/check_environment.sql | docker exec -i gadgetbox-warehouse psql -U gadgetbox -d gadgetbox`

Connection settings for tools (DBeaver, Power BI, Python): host `localhost`, port `5432`,
database, user and password from your `.env`.

### Stop or reset

    docker compose -f infrastructure/docker-compose.yml --env-file .env down      # stop, keep data
    docker compose -f infrastructure/docker-compose.yml --env-file .env down -v   # stop and delete all data

The files in `sql/init/` run only when the database is empty. After changing them, reset with `down -v`.

### 5. Load orders into staging (US-07)

Install the Python packages of all project parts (once):

    uv sync --all-packages

Until the real generator exists (US-01, US-02), create a small sample with deliberate defects
and load it:

    uv run python scripts/make_sample_orders.py
    uv run python src/etl/orders/load_orders.py --input data/sample

The loader reads `customers.csv`, `orders.csv` and `order_lines.csv`, writes valid rows to
`staging.raw_*`, invalid rows to `staging.reject_log` with a reason, and one row per file to
`staging.load_log` (start and end time, rows read / loaded / rejected). Running it again on the
same files replaces the earlier load, so no duplicates are created.

Check the result:

    Get-Content sql/check_orders_load.sql | docker exec -i gadgetbox-warehouse psql -U gadgetbox -d gadgetbox

Unit tests for the validation rules (no database needed):

    uv run pytest tests/test_etl

Data generation with the real generator: _to be added_ (US-01, US-02).

## Working agreement

- No direct commits to `main`; every change goes through a pull request.
- Branch names: `feature/short-description`.
- At least one reviewer per pull request (code review is part of the Definition of Done).
- Meaningful commit messages, not "fix" or "update".
- Tasks and backlog: GitHub Projects.

## Project status

| Sprint | Weeks | Goal | Status |
|---|---|---|---|
| 0 | 1-2 | Organisation and requirements analysis | In progress |
| 1 | 3-4 | Architecture and first data | Planned |
| 2 | 5-6 | Warehouse and basic KPIs | Planned |
| 3 | 7-8 | All Must requirements | Planned |
| 4 | 9-10 | Should requirements | Planned |
| 5 | 11-12 | Could items, stabilisation, handover | Planned |

## License

MIT, see [LICENSE](LICENSE).