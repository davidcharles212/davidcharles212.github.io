# CLAUDE.md

## Project Overview

Forum account management system with FastAPI backend and React frontend.

## Key Paths

- `backend/app/routes/forum_accounts.py` — Forum account import endpoints (single, bulk JSON, file upload, verified bulk)
- `backend/app/models/forum_account.py` — ForumAccount SQLAlchemy model
- `backend/app/services/forum_scraper.py` — Platform normalization and account verification
- `backend/app/database.py` — Database engine and session management
- `backend/app/main.py` — FastAPI app entry point
- `frontend/src/components/ForumAccountsPage.jsx` — Bulk import UI (file upload + JSON paste)
- `scripts/export_cookies.js` — Browser console script to export XenForo cookies

## API Endpoints

- `POST /api/forum-accounts/import` — Single account import
- `POST /api/forum-accounts/import-bulk` — Bulk JSON import
- `POST /api/forum-accounts/import-file` — CSV/JSON file upload import
- `POST /api/forum-accounts/import-bulk-verified` — Bulk import with background verification

## Running Tests

```bash
cd backend && python -m pytest tests/ -v
```
