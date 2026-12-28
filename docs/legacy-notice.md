# Historical edition — provenance and evaluation limits

The root `backend/`, `frontend/`, `notebooks/`, `dev/` and original screenshot/plot files are preserved unchanged to retain the original project history. For current use, start at [`portfolio-edition`](../portfolio-edition/README.md) and train its model yourself.

The public historical notebook identifies an external Kaggle housing dataset, but its executed outputs show:

- Initial input shape **(6020, 21)**.
- Cleaned shape **(5376, 13)** and a train/test split of **4300 / 1076** rows.
- Linear regression MAE ₹3,484,949, RMSE ₹4,834,999, R² 0.429; random forest MAE ₹3,601,559, RMSE ₹4,967,224, R² 0.397.

Those numbers agree with the related [earlier original project's README](https://github.com/hamedxx420-rgb/-/tree/3ac5db2a7fbb72fd477f886c7295ff7cfd06715e/house-price-project), which identifies these values as synthetic-data results. The two repositories also contain an identical model artifact (`SHA-256 246cb9fdf0ae2903951b134aa0de431b36cb16af166f923ac4fe52b640171740`) and identical predicted-versus-actual plot (`SHA-256 2d0bd9b4aff81338b48e4e5ec48b31183147ce89ace42ba7dc853ea69399b461`). The real Kaggle CSV is absent, so no real-market training result is established by these files. Treat the preserved notebook, committed pickles, figures, older UI text and older documentation as historical synthetic-data evidence, not a current valuation tool or a verified 187,000-row experiment.

The historical notebook also selects the model using the reported test set and applies some dataset-level preprocessing before splitting. Its older scores are therefore **not directly comparable** with the newer, separate validation-selected/test-evaluated synthetic experiment. The newer procedure is designed to make evidence more interpretable, not to claim improved numerical accuracy on a different split.

The Portfolio Edition does not require the historical model artifacts or old plots. It regenerates its own synthetic CSV and locally trains a fresh pipeline. Never load a pickle or joblib file without verifying its origin.
