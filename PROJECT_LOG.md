# Project Log

## 2026-03-01 — De-Reddit UI + Unified Source Scanner

### Changes

- Renamed Discovery page to "Content Sources" with source-type dropdown (Reddit, Forums, External, All)
- Created unified scan trigger API at `/api/scan/start` that dispatches to appropriate scrapers
- Added scan status endpoint at `/api/scan/status` and source health endpoint at `/api/scan/sources`
- Replaced all Reddit-centric terminology in the UI:
  - "Subreddit Discovery" → "Content Sources"
  - "Start Wave" → "Start Scan"
  - "Seed Subreddits" → source-appropriate labels (Seed subreddits / Target usernames / Creator URLs)
- Updated Control Center to show stats by source type (Reddit, Forums, External) instead of wave number
- Updated Sidebar navigation: "Discovery" → "Content Sources"
- Created `SourcesPage.jsx` with source health panel, scan form, and recent scans display
- Created `ControlCenter.jsx` with "Content Acquisition" card and "Start Scan" button
- Updated `Dashboard.jsx` and `QuickActions.jsx` to use unified scan terminology
- Backend: `unified_scan.py` router, `ScrapeOrchestrator` service, models for RefreshJob/ForumAccount/Image
- All existing endpoints remain backwards compatible
