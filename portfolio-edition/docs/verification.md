# Reproduction checks

Checks executed on a fresh source-only copy of this edition:

- Generated 6,020 synthetic rows, then trained the model using the documented command. 5,054 usable rows, 1,011 final held-out rows. Linear regression selected by validation MAE; independent test MAE ₹4,367,907.44, R² 0.1329987820. Median baseline test MAE ₹5,409,735.10. Results are synthetic only and substantial error remains.
- `python -m unittest discover -s tests -v` (from `backend/`): **13 tests passed**.
- `npm ci` and `npm run build` (from `frontend/`): TypeScript/Vite build passed, 40 modules transformed.
- `python frontend/tests/live_http.py` (repository root): actual built frontend Vite preview and local FastAPI server; health & metadata proxy checks, sample POST prediction (₹8,296,011.83 on generated data) and invalid fractional count rejection (422) passed.
- Fresh QA (28 Dec 2026): the standalone Chromium smoke test passed desktop metadata, invalid-input feedback, example form, real HTTP prediction, result warning, back navigation, mobile fit, and no page errors. Independent 390×844 mobile testing also passed real inference, warning and no horizontal overflow.
- The synthetic generator path is anchored to its own directory; invocation from the portfolio edition root generated all 6,020 rows and the full training command and 13 backend tests passed again.

## Version 2.1 regression pass (28 Dec 2026)

- Trained the deterministic synthetic generator again (6,020 rows), with the same final partition and metrics: 5,054 usable, 1,011 held out; MAE ₹4,367,907.44, median baseline MAE ₹5,409,735.10, R² 0.1329987820. No holdout-driven retuning or model-accuracy claim.
- **26/26 backend tests passed**: original 13 + model-bundle integrity, fitted categories, all numeric development ranges, result metadata consistency, and clear 503 responses when the model is unavailable.
- Actual TypeScript/Vite production build, FastAPI HTTP integration and real Chromium desktop/mobile browser test passed. Added trained-option filtering, out-of-support numeric validation, draft retention, reference MAE visible on the result screen, safe handling of malformed metadata and rejection of a response from a changed model.
- The current synthetic-data form and result screenshots below come from the built frontend and actual local API; historical images remain separate as repository evidence.

## Authentic desktop and mobile evidence

The following images are actual local app captures against the generated demonstration model, not mockups or real-market claims.

| Desktop form | Desktop result |
|---|---|
| ![Form](ghar-home.jpg) | ![Result](ghar-result.jpg) |

| Mobile form | Mobile result |
|---|---|
| ![Mobile form](ghar-mobile.jpg) | ![Mobile result](ghar-mobile-result.jpg) |

Generated model, CSV, dependency installation and compiled outputs were intentionally removed after testing. Run the documented training and build steps to reproduce them. No real-market validation claimed.
