# website

Static site for this study (Vite and TypeScript). `build/project_data.py` projects the claims and the 40 evaluation prompts into `public/data.json` and asserts the per-prompt means reproduce the validated values; `build/check_projection.py` compares every row back to the run and the parquet. `tools/check_export.py <card.json>` accepts or rejects a ranking card exported from the query bench.

- Install: `npm ci`
- Build: `npm run build` (writes `dist/`; needs `../environment/.venv` and the ratings parquet)
- Check: `npm run check`
- Preview: `npm run preview` (127.0.0.1 only)
- Base path: set `SITE_BASE` before building (default `./`).

Design notes are in `UI-SPEC.md` and `UNSLOP_REVIEW.md`.
