> 🚀 **free trading signals — daily picks** — [start here](https://194-242-56-10.sslip.io/m/gh)

# DemandIQ

[![Verify](https://github.com/Krishnasali/DemandIQ/actions/workflows/verify.yml/badge.svg)](https://github.com/Krishnasali/DemandIQ/actions/workflows/verify.yml) · Python 3.12 · FastAPI · React · TypeScript

Compare a recursive forecast against last week’s demand across held-out periods.

![DemandIQ desktop dashboard](docs/desktop.png)

[Mobile screenshot](docs/mobile.png) · [Sample metrics](preview.svg)

## Try the workflow

Provide dates and units in a daily UTF-8 CSV. Use YYYY-MM-DD, sorted with no gaps, and 140–5,000 nonnegative observations. Choose a horizon from one to 28 days. In each of three non-overlapping test windows, the model learns only from earlier observations. Every forecast then builds recursively on its own predictions. The benchmark is last week’s demand repeated. MAE is expressed in units per day.

Extra Trees and XGBoost use lags at one, seven, fourteen and twenty-eight days, plus moving averages and weekly phase. To use the optional LSTM, install **python -m pip install -r recurrent.txt**. Its 28-step window is scaled from the training segment. Training on CPU can take a few minutes.

Forecast bands combine absolute residuals from the three windows. They are approximate and particularly unstable with short horizons. Promotions, closures and stockouts are absent from the training inputs.

## How it works

```mermaid
flowchart LR
  A["Validate daily history"] --> B["Backtest three origins"] --> C["Refit and forecast"]
```

[Analysis engine](engine.py) · [HTTP API](app.py) · [Dashboard](web/src/main.tsx) · [Domain tests](test_engine.py)

## Start with Docker

Run from the project root. Open [the dashboard](http://127.0.0.1:8000) and use the sample input first.

```sh
docker build -t demandiq .
docker run --rm -p 127.0.0.1:8000:8000 demandiq
```

The single container uses SQLite for recent activity. For persistent PostgreSQL history, set a local, URL-safe `DB_PASSWORD` in your environment or an untracked `.env` file and run `docker compose up --build`. Remember to stop the standalone container first. The activity table stores mode and timestamp only.

## Native development

On a native installation, first install **libgomp1** or its equivalent for your OS. Docker includes these utilities. Use Python 3.12 and Node.js 22. Create and activate a virtual environment before installing dependencies.

```sh
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux and macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
npm --prefix web install
npm --prefix web run build
python -m uvicorn app:app --reload
```

Open [interactive API docs](http://127.0.0.1:8000/docs). Try `GET /api/demo`, then submit a multipart request to `POST /api/analyze`. The fields are `mode`, `query` and optional `files`. The allowed modes are **Extra trees**, **Seasonal naïve**, **XGBoost**, **LSTM**. The upload limit is 16 MiB total. Reset restores the sample. Download JSON for analysis or print the report to PDF.

## Verification

Run `python -m unittest -v` from the repository root. GitHub Actions verifies the Python suite, compiles the frontend, submits the sample in Chrome at desktop and mobile sizes and tests the JSON export. Download **dashboard-previews** from a successful [workflow run](https://github.com/Krishnasali/DemandIQ/actions) for browser screenshots. The screenshots show the synthetic example in Chrome.
This is a single-user portfolio project. Run it locally with trusted inputs. It has no user authentication or multi-tenant isolation. The demo is for learning and evaluation.

Maintained by [Krishna Sali](https://github.com/Krishnasali) · Developed with AI assistance.


---

### 📡 Signals & updates

- **free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
- Daily picks, fresh setups. [Open →](https://194-242-56-10.sslip.io/m/gh)
