# Master Sheet

A client data management system that consolidates onboarding, operations, and portfolio data from Excel uploads into a unified master sheet. Built as a migration from a legacy Laravel/MySQL system to a modern FastAPI + React stack.

## Tech Stack

### Frontend
- **React 19** with TypeScript
- **Vite 6** (dev server and build tool)
- **Tailwind CSS 4** (utility-first styling)
- **TanStack React Query 5** (server state management)
- **React Router 7** (client-side routing)

### Backend
- **FastAPI** (async Python web framework)
- **SQLAlchemy 2.0** with async support (ORM)
- **MySQL** (database)
- **Alembic** (database migrations)
- **openpyxl** (Excel file parsing)
- **Pydantic v2** with pydantic-settings (validation and configuration)
- **aiomysql** (async MySQL driver)

## Project Structure

```
masterfile/
├── src/                          # Frontend source (React)
│   ├── api/
│   │   └── client.ts             # API client (fetch wrapper)
│   ├── components/
│   │   ├── DataTable.tsx          # Master sheet data table with search
│   │   ├── FileUploadCard.tsx     # Drag-and-drop Excel upload card
│   │   └── Pagination.tsx         # Table pagination controls
│   ├── pages/
│   │   ├── UploadPage.tsx         # Upload center for all three data sources
│   │   └── MasterSheetPage.tsx    # Consolidated master sheet view
│   ├── types/
│   │   └── index.ts              # TypeScript interfaces
│   ├── App.tsx                   # Root component with routing and nav
│   ├── main.tsx                  # Entry point (React Query + Router providers)
│   └── index.css                 # Tailwind import
├── mastersheet/                  # Backend source (FastAPI)
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py         # Settings (env-based, pydantic-settings)
│   │   │   └── excel_utils.py    # Parsing helpers (PAN, email, date, decimal, bool)
│   │   ├── db/
│   │   │   ├── base.py           # SQLAlchemy Base + TimestampMixin
│   │   │   └── session.py        # Async engine and session factory
│   │   ├── models/
│   │   │   ├── onboarding.py     # OnboardingData model (10 columns)
│   │   │   ├── operations.py     # OperationsData model (100+ columns)
│   │   │   └── portfolio.py      # PortfolioData model (~30 columns)
│   │   ├── routers/
│   │   │   ├── upload.py         # POST endpoints for Excel upload
│   │   │   └── mastersheet.py    # GET endpoint for joined master sheet
│   │   ├── schemas/
│   │   │   ├── upload.py         # ImportResultSchema
│   │   │   └── mastersheet.py    # MasterSheetRow + PaginatedMasterSheet
│   │   ├── services/
│   │   │   └── import_service.py # Excel parsing + upsert logic
│   │   └── main.py              # FastAPI app factory
│   ├── alembic/
│   │   ├── versions/            # Migration scripts
│   │   ├── env.py               # Alembic environment (async-aware)
│   │   └── script.py.mako       # Migration template
│   ├── alembic.ini              # Alembic configuration
│   ├── requirements.txt         # Python dependencies
│   ├── .env                     # Environment variables (not committed)
│   └── .env.example             # Environment variable template
├── package.json                 # Frontend dependencies and scripts
├── vite.config.ts               # Vite config (React plugin, Tailwind, @ alias)
├── tsconfig.json                # TypeScript project references
├── tsconfig.app.json            # App TypeScript config (strict mode, path aliases)
└── tsconfig.node.json           # Node TypeScript config (for vite.config.ts)
```

## Features

### Excel Upload
- Upload three types of Excel (.xlsx) files: **Onboarding**, **Operations**, and **Portfolio**
- Drag-and-drop or file browser upload interface
- Per-row validation with detailed error reporting
- Upsert logic: duplicate PAN records are updated, never duplicated
- Batch commits (every 100 rows) for performance
- Import results summary: imported, updated, skipped, and error counts

### Master Sheet View
- Consolidated view joining all three data sources on PAN
- Server-side pagination (25/50/100 rows per page)
- Client-side search by PAN or name
- Data quality flags:
  - Rows with **missing PAN** highlighted in amber
  - Rows with **PAN mismatch** (between onboarding and operations) highlighted in red
- Summary statistics: total records, missing PAN count, PAN mismatch count
- Currency formatting in Indian number format (INR)

### Data Model
Three Excel sources are joined on PAN (Permanent Account Number):

| Source | Join Key | Key Fields |
|--------|----------|------------|
| **Onboarding** | `pan` | first_name, last_name, dob, client_id, mobile, email, address, rm_name |
| **Operations** | `pan` | 100+ fields: personal, address, KYC, billing, financial, team assignments |
| **Portfolio** | `client_pan` | debt, equity, hybrid, liquid, arbitrage, total AUM, allocation % |

### Import Rules
- **PAN**: uppercased and trimmed
- **Email**: lowercased and trimmed
- **Dates**: handles Excel serial numbers, datetime objects, and string formats (DD/MM/YYYY, YYYY-MM-DD, DD-MM-YYYY, DD-Mon-YYYY)
- **Decimals**: strips Indian-format commas (1,00,000 -> 100000)
- **Booleans**: accepts yes/no, 1/0, true/false
- **Skip rules**: empty rows, rows missing both name and PAN (onboarding/operations), rows missing both client name and client_pan (portfolio)

## Setup

### Prerequisites
- **Node.js** >= 18
- **Python** >= 3.11
- **MySQL** >= 8.0

### Backend Setup

```bash
cd mastersheet

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your MySQL credentials

# Run database migrations
alembic upgrade head

# Start the backend server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
# From the project root (masterfile/)

# Install dependencies
npm install

# Start the dev server
npm run dev
```

### Environment Variables

Create `mastersheet/.env` based on `.env.example`:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_NAME=mastersheet

# For Alembic migrations (sync URL)
DATABASE_URL=mysql+pymysql://your_db_user:your_db_password@localhost:3306/mastersheet
```

## Running the Application

| Service | Command | URL |
|---------|---------|-----|
| Frontend (dev) | `npm run dev` | http://localhost:5173 |
| Backend (dev) | `uvicorn app.main:app --reload --port 8000` | http://localhost:8000 |
| Build frontend | `npm run build` | Output in `dist/` |
| Preview build | `npm run preview` | http://localhost:4173 |

The frontend communicates with the backend via `http://localhost:8000/api/v1`. CORS is configured to allow the Vite dev server origin (`http://localhost:5173`).

## API Endpoints

All endpoints are prefixed with `/api/v1`.

### Upload

| Method | Path | Description | Request | Response |
|--------|------|-------------|---------|----------|
| `POST` | `/upload/onboarding` | Import onboarding Excel | `multipart/form-data` (field: `file`) | `ImportResultSchema` |
| `POST` | `/upload/operations` | Import operations Excel | `multipart/form-data` (field: `file`) | `ImportResultSchema` |
| `POST` | `/upload/portfolio` | Import portfolio Excel | `multipart/form-data` (field: `file`) | `ImportResultSchema` |

**ImportResultSchema:**
```json
{
  "total_rows": 150,
  "imported": 120,
  "updated": 25,
  "skipped": 5,
  "errors": ["Row 42: some error message"]
}
```

### Master Sheet

| Method | Path | Description | Query Params | Response |
|--------|------|-------------|--------------|----------|
| `GET` | `/mastersheet` | Paginated joined view | `page` (default: 1), `page_size` (default: 50, max: 100) | `PaginatedMasterSheet` |

**PaginatedMasterSheet:**
```json
{
  "items": [
    {
      "first_name": "John",
      "last_name": "Doe",
      "pan": "ABCDE1234F",
      "aum": "500000.00",
      "debt": "100000.00",
      "equity": "300000.00",
      "missing_pan": false,
      "pan_mismatch": false
    }
  ],
  "page": 1,
  "page_size": 50,
  "total_count": 1200,
  "total_pages": 24
}
```

### Health

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | API status message |
| `GET` | `/health` | Health check |

## Architecture

```
                    ┌─────────────────────┐
                    │   React Frontend    │
                    │   (Vite :5173)      │
                    └────────┬────────────┘
                             │ fetch()
                             │
                    ┌────────v────────────┐
                    │   FastAPI Backend   │
                    │   (Uvicorn :8000)   │
                    ├─────────────────────┤
                    │  /api/v1/upload/*   │──── openpyxl ──── .xlsx files
                    │  /api/v1/mastersheet│
                    └────────┬────────────┘
                             │ async SQLAlchemy
                             │
                    ┌────────v────────────┐
                    │       MySQL         │
                    │                     │
                    │  onboarding_data    │
                    │  operations_data    │──── JOINed on PAN
                    │  portfolio_data     │
                    └─────────────────────┘
```

The master sheet query performs LEFT JOINs from `operations_data` to `onboarding_data` (on `pan`) and then to `portfolio_data` (on `client_pan`), with computed flags for missing or mismatched PAN values.
