# Reproduction checks

Checks executed on a fresh source-only copy of this edition:

- Generated 6,020 synthetic rows, then trained the model using the documented command. 5,054 usable rows, 1,011 final held-out rows. Linear regression selected by validation MAE; independent test MAE ₹4,367,907.44, R² 0.1329987820. Median baseline test MAE ₹5,409,735.10. Results are synthetic only and substantial error remains.
- `python -m unittest discover -s tests -v` (from `backend/`): **13 tests passed**.
- `npm ci` and `npm run build` (from `frontend/`): TypeScript/Vite build passed, 40 modules transformed.
- `python frontend/tests/live_http.py` (repository root): actual built frontend Vite preview and local FastAPI server; health & metadata proxy checks, sample POST prediction (₹8,296,011.83 on generated data) and invalid fractional count rejection (422) passed.
- The standalone automated Chromium test was blocked by an unavailable binary. Separate desktop managed-browser screenshots capture the actual connected form and successful prediction: `screenshot-form.jpg`, `screenshot-result.jpg`. No automated browser suite or mobile-layout check is claimed. `frontend/tests/browser_smoke.py` remains available for local browser QA.

Generated model, CSV, dependency installation and compiled outputs were intentionally removed after testing. Run the documented training and build steps to reproduce them. No real-market validation claimed.
