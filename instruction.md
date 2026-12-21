# Cold Chain Supply

An AI agent project for monitoring refrigerated logistics. It uses GPS, temperature, route and risk data stored in Microsoft SQL Server.

The course this follows hosts the dataset and database on AWS. This version runs SQL Server **locally in Docker**, so it needs no cloud account.

## Progress

- [x] Run SQL Server 2022 in Docker
- [x] Set up the Python environment and SQL Server driver
- [x] Write the script that loads the CSV into SQL Server
- [x] Connect to the database from VS Code
- [ ] Ingest the SOP documents
- [ ] Set up database roles and permissions
- [ ] Build the agent tools and LangGraph workflow
- [ ] Build the Streamlit UI and audit logging
- [ ] Deploy to AWS EC2 with GitHub Actions

## How it differs from the course

| Course | This project |
|---|---|
| Dataset uploaded to AWS S3 | Dataset in `data/raw/` |
| SQL Server on AWS | SQL Server in a Docker container |
| Connects to a public IP | Connects to `127.0.0.1` |
| Conda environment | Python `venv` |

## Project structure

```text
FDE/
├── data/
│   ├── raw/
│   │   └── dynamic_supply_chain_logistics_dataset.csv
│   └── source/
│       └── data.txt
├── scripts/
│   └── ingest_script_data.py
├── .env                  # not committed
├── .gitignore
├── docker-compose.yml
├── README.md
└── requirement.txt
```

## Setup (Windows, PowerShell)

You need Docker Desktop, Python 3 (built with 3.13), Git, and the ODBC driver:

```powershell
winget install --id Microsoft.msodbcsql.18 -e
```

### 1. Clone the project

```powershell
git clone https://github.com/Adityaz23/Cold-Chain-Supply.git
cd Cold-Chain-Supply
```

### 2. Create `.env`

Create it in the project root:

```dotenv
SQL_SERVER_HOST=127.0.0.1
SQL_SERVER_PORT=1433
DB_USER=sa
DB_PASSWORD=choose_your_own
DB_NAME=ColdChain
```

The password needs at least 8 characters, with uppercase, lowercase and numbers. Avoid `$`, `#`, `;`, `{`, `}`, quotes and spaces. Never commit this file.

### 3. Start SQL Server

```powershell
docker compose up -d
docker compose logs sqlserver | Select-String "ready for client", "ERROR:"
```

Wait until you see `SQL Server is now ready for client connections`.

### 4. Install the Python packages

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirement.txt
```

The packages used so far are `pandas`, `sqlalchemy`, `python-dotenv` and `pyodbc`.

### 5. Create the database

Connect with the **SQL Server (mssql)** extension in VS Code:

| Field | Value |
|---|---|
| Server name | `127.0.0.1` |
| Port | `1433` |
| Trust server certificate | Yes |
| Authentication type | SQL Login |
| User name | `sa` |
| Password | `DB_PASSWORD` from `.env` |
| Database name | Leave empty the first time |

Then run:

```sql
CREATE DATABASE ColdChain;
```

### 6. Load the data

```powershell
python .\scripts\ingest_script_data.py
```

Check the result:

```sql
SELECT COUNT(*) AS total_rows FROM ColdChain.dbo.TBL_SC_FLEET_HIST_RAW;
```

## What the ingest script does

It reads the CSV, keeps nine columns, and renames them to look like an old enterprise system:

| CSV column | Database column |
|---|---|
| `timestamp` | `TS_UTC` |
| `vehicle_gps_latitude` | `V_LAT` |
| `vehicle_gps_longitude` | `V_LON` |
| `iot_temperature` | `IOT_TEMP_VAL_C` |
| `cargo_condition_status` | `CGO_COND_CD` |
| `risk_classification` | `RISK_CLS_TXT` |
| `delay_probability` | `DELAY_PROB_DEC` |
| `port_congestion_level` | `PRT_CNG_LVL` |
| `route_risk_level` | `RT_RSK_IDX` |

It also adds `SYS_INGEST_FLAG`, set to `Y`, and writes everything to `dbo.TBL_SC_FLEET_HIST_RAW`. Each run **replaces** that table.

## Everyday commands

| Task | Command |
|---|---|
| Start the database | `docker compose up -d` |
| Stop it and keep the data | `docker compose stop` |
| Check that it is running | `docker ps` |
| See the logs | `docker compose logs sqlserver --tail 30` |

> **Warning:** `docker compose down -v` permanently deletes the database.

## Errors we hit and how we fixed them

### Git and GitHub

| Error | Cause | Fix |
|---|---|---|
| `remote origin already exists` | The remote was already set | Harmless. Use `git remote set-url origin <url>` to change it |
| `Permission denied to <other account>` (403) | Windows had saved a login for a different GitHub account | Put the right username in the URL: `https://<username>@github.com/<username>/<repo>.git` |
| `.env` was included in a commit | It was not in `.gitignore` | The push had been rejected, so it was removed with `git rm --cached .env`, a `.gitignore` entry and `git commit --amend` |
| `rejected (non-fast-forward)` | GitHub had a commit that was missing locally | `git pull --rebase origin main`, then push |

### Python

| Error | Cause | Fix |
|---|---|---|
| `conda: command not found` | Conda was not installed | Used `venv` instead |
| `Unable to copy venvlauncher.exe` | Tried to recreate `.venv` while it was active | Harmless. Create it only once |
| `Import "pandas" could not be resolved` | Packages were not installed in `.venv` | Install the packages, then select the `.venv` interpreter in VS Code |
| `No overloads for "rename"` | False alarm from the Pylance type checker | Rename first, then select: `df.rename(columns=m)[list(m.values())]` |
| Wrong column name (`iot_temprature`) | Typo, found while reviewing the code | Changed to `iot_temperature` |
| `Can't load plugin: mssql.psyodbc` | Typo in the connection URL | Changed `psyodbc` to `pyodbc` |

### Database connection

| Error | Cause | Fix |
|---|---|---|
| `Data source name not found` | The driver was missing, or its name did not match | Install ODBC Driver 18 and use its exact name |
| `Neither DSN nor SERVER keyword supplied` | Mistake in the connection string | Rewrote it, with a `;` after every setting |
| `Password validation failed` in the Docker logs | The password was too weak, so SQL Server did not finish starting | Set a stronger password, then recreated the empty container |
| `Target machine actively refused it` | First the container was stopped. Later it was running, but `localhost` did not connect, most likely because it resolved to IPv6 while Docker listened on IPv4 only | Start the container, and use `127.0.0.1` instead of `localhost` |
| `Login failed for user 'sa'` in VS Code | Usually a password that does not match the container's | Copy `DB_PASSWORD` from `.env` |
| `Invalid object name 'dbo.TBL_SC_FLEET_HIST_RAW'` | The table was not in `ColdChain`. It was most likely loaded into `master` | Set `DB_NAME=ColdChain`, check that the script uses it, and run the script again |

### Working connection code

```python
db_name = os.getenv("DB_NAME", "ColdChain")

params = urllib.parse.quote_plus(
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={db_host},{db_port};"
    f"DATABASE={db_name};"
    f"UID={db_user};"
    f"PWD={db_password};"
    "TrustServerCertificate=yes;"
)

engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
```

## What we learned

- Read the **last line** of a Python traceback first. It usually names the real problem.
- A container that says `Started` may not be ready yet. Check its logs.
- Run `git status` before every commit to catch files like `.env`.
- When a table seems to be missing, check which database you are connected to.

## Acknowledgements

Based on [Complete End To End AI Forward Deployed Engineer (FDE) Project Implementation](https://www.youtube.com/watch?v=FSZhPDzESPU) by Krish Naik.

## Author

**Aditya Kumar Soni** · [GitHub](https://github.com/Adityaz23) · [LinkedIn](https://www.linkedin.com/in/aditya-soni-83225a22b)
