# Cold Chain Supply

An AI agent for monitoring refrigerated logistics. It works with GPS, truck temperature, route and telemetry data stored in SQL Server, and uses standard operating procedures (SOPs) to help decide what to do when a shipment is at risk.

> **Status:** in development. AWS deployment is planned.

## The problem

Cold chain goods can spoil when a truck gets too warm or runs late. The data needed to spot this is usually spread across several systems, and someone has to check it by hand and look up the right procedure. This project brings the data and the procedures together behind one agent.

## What it covers

- **Logistics data** in SQL Server: GPS, temperature, routes and telemetry
- **SOP ingestion**, so the agent can refer to written procedures
- **Agent tools** for querying the data
- **LangGraph workflow** that manages the agent's state and steps
- **Database roles and permissions** that limit what the agent can access
- **Streamlit UI** for working with the agent
- **Audit logging** of agent activity

## Architecture

```mermaid
flowchart LR
    U[User] --> UI[Streamlit UI]
    UI --> A[LangGraph agent]
    A --> T[Agent tools]
    T --> DB[(SQL Server)]
    T --> S[SOP documents]
    A --> L[Audit log]
```

## Tech stack

| Part | Technology |
|---|---|
| Language | Python |
| Agent | LangGraph |
| Database | SQL Server |
| UI | Streamlit |
| CI/CD (planned) | GitHub Actions |
| Hosting (planned) | AWS EC2 |

## Getting started

### Prerequisites

- Python 3 and Git
- SQL Server (Developer edition is free for development)
- Microsoft ODBC Driver for SQL Server
- An API key for your LLM provider

### 1. Clone the repository

```bash
git clone https://github.com/Adityaz23/Cold-Chain-Supply.git
cd Cold-Chain-Supply
```

### 2. Create a virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install the dependencies

<!-- TODO: change this if the project does not use requirements.txt -->

```bash
pip install -r requirements.txt
```

### 4. Add your environment variables

Create a `.env` file in the project root.

<!-- TODO: match these names to the ones used in the code -->

```env
DB_SERVER=localhost
DB_NAME=your_database
DB_USER=your_user
DB_PASSWORD=your_password
LLM_API_KEY=your_api_key
```

Never commit `.env`. Make sure it is listed in `.gitignore`.

### 5. Set up the database

<!-- TODO: add the names of your .sql scripts, in the order they run -->

Run the SQL scripts to create the tables, load the data, and set up the roles and permissions.

### 6. Run the app

<!-- TODO: replace app.py with your Streamlit file -->

```bash
streamlit run app.py
```

Streamlit opens at <http://localhost:8501> by default.

## Roadmap

- [ ] Deploy the app to AWS EC2 with GitHub Actions
- [ ] Move the database to AWS

## Acknowledgements

Built while following [Complete End To End AI Forward Deployed Engineer (FDE) Project Implementation](https://www.youtube.com/watch?v=FSZhPDzESPU) by Krish Naik.

## Author

**Aditya Kumar Soni** · [GitHub](https://github.com/Adityaz23) · [LinkedIn](https://www.linkedin.com/in/aditya-soni-83225a22b)

**This is to check if the Adityaz23 is showing or not.**
