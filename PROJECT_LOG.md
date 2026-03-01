# Project Log

## 2026-03-01 — Bulk Account Import

**Problem:** Forum account pools are empty or nearly empty (SMG: 3, Simpcity: 0, Nudostar: 0). Moishe alert firing for empty account pools. No bulk import existed — only single-account import.

**Solution:** Added bulk import endpoints and frontend UI:

- `POST /api/forum-accounts/import-bulk` — accepts JSON array of accounts
- `POST /api/forum-accounts/import-file` — accepts CSV or JSON file upload
- `POST /api/forum-accounts/import-bulk-verified` — bulk import with background cookie verification
- Frontend `BulkImportSection` component with file upload and JSON paste
- `scripts/export_cookies.js` browser helper for extracting XenForo cookies

**Key decisions:**
- Duplicate accounts are updated (not rejected) to support cookie refresh
- Invalid accounts are skipped with per-account error reporting
- Verified import runs health checks in background to avoid blocking the request
