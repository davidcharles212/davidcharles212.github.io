# CLAUDE.md

## Key Paths

- `backend/app/routes/unified_scan.py` - Unified scan trigger API
- `frontend/src/components/SourcesPage.jsx` - Multi-source scanning UI
- `frontend/src/components/control-center/ControlCenter.jsx` - Pipeline control center
- `frontend/src/components/Sidebar.jsx` - Navigation sidebar
- `frontend/src/components/Dashboard.jsx` - Dashboard overview
- `frontend/src/components/QuickActions.jsx` - Quick action buttons
- `frontend/src/api/scan.js` - Scan API client
- `backend/app/services/scrape_orchestrator.py` - Scrape orchestrator service
- `backend/app/models/__init__.py` - SQLAlchemy models (RefreshJob, ForumAccount, Image)

## Code Rules

- No component file over 500 lines. Extract sub-components before hitting this limit.
- Always test with pytest before committing.
- DB enums use `gargantuan` (not `very_large`) for size fields.

## UI Terminology

- Use "Content Sources" not "Subreddit Discovery"
- Use "Start Scan" not "Start Wave"
- Use "source" not "subreddit" in generic UI contexts
- Use source-appropriate terms when referring to a specific source type
