# SHAP LOGP

Explainable molecular logP prediction from SMILES using RDKit MACCS fingerprints, XGBoost, and SHAP.

## Project overview

This project builds an interpretable machine learning workflow for predicting molecular logP values from SMILES strings. The main purpose is not to produce the most accurate possible logP predictor. Instead, the project is designed as an explainable and educational workflow showing how structural fragments and molecular features can contribute to predicted logP values.

Molecules are converted into RDKit MACCS key fingerprints, an XGBoost regression model is trained on those features, and SHAP is used to explain the model both globally and locally. The workflow includes reusable Python helper files so that saved models and pipelines can be loaded outside the notebooks.

## Why this project was made

logP is a key physicochemical property in drug discovery because it relates to molecular lipophilicity, permeability, solubility, and distribution behavior. Many machine learning models can predict logP, but their predictions are often difficult to interpret.

This project focuses on interpretability:

- MACCS keys provide predefined structural feature indicators that are easier to explain than many larger molecular fingerprints.
- SHAP visualizations show how the trained model uses those structural keys.
- Human-readable MACCS labels are used so plots can refer to interpretable structural patterns rather than only raw feature names such as `MACCS_145`.
- A local diazepam example connects a prediction, a molecular structure, and a SHAP waterfall explanation.

## Dataset

The source dataset is the SangsterLogP dataset on Zenodo:

https://doi.org/10.5281/zenodo.19387551

Please cite the SangsterLogP Zenodo dataset when reusing the data or workflow.

The original project file is:

- `Datasets.xlsx`

The data preparation notebook filters the dataset to the `P` subset from the `Ionisation-based class` column. This subset was used because it represents the highest-confidence original logP values and contains enough datapoints for model training.

The cleaned modelling dataset keeps only:

- `SMILES`
- `logP`

During preparation, `logP` is converted to numeric format and rows missing `SMILES` or numeric `logP` are removed.

The cleaned dataset saved by the project is:

- `sangsterlogp_P_smiles_logp.csv`

This file contains 13,804 rows and 2 columns.

## Workflow / project pipeline

The visible notebook order is:

1. `data_preparation.ipynb`
2. `feature_generation_and_model_training.ipynb`
3. `SHAP.ipynb`

The workflow is:

1. Load `Datasets.xlsx`.
2. Filter to `Ionisation-based class == "P"`.
3. Keep only `SMILES` and `logP`.
4. Convert `logP` to numeric values and remove incomplete rows.
5. Save the cleaned dataset as `sangsterlogp_P_smiles_logp.csv`.
6. Split the cleaned data into train, validation, and test sets using a random split with `random_state=42`.
7. Convert SMILES strings into 166 MACCS key features.
8. Train an XGBoost regressor using selected hyperparameters from a prior Optuna search.
9. Save the trained model, reusable pipeline, featurizer, feature matrices, SMILES splits, and target splits.
10. Use SHAP to explain global model behavior and individual predictions.

## Feature generation

Feature generation is implemented in:

- `maccs_featurizer.py`

The file defines a reusable `MACCSFeaturizer` class compatible with scikit-learn pipelines. It accepts a dataframe, series, list, array, or single SMILES string, canonicalizes valid SMILES using RDKit, and converts each molecule into RDKit MACCS keys.

RDKit returns 167 MACCS bits where bit 0 is unused. The project keeps:

- `MACCS_1` through `MACCS_166`

The generated feature matrices are:

- `X_train_maccs.csv` - 8,834 rows x 166 features
- `X_valid_maccs.csv` - 2,209 rows x 166 features
- `X_test_maccs.csv` - 2,761 rows x 166 features

The corresponding SMILES splits are:

- `X_train_smiles.csv`
- `X_valid_smiles.csv`
- `X_test_smiles.csv`

The corresponding target files are:

- `y_train.csv`
- `y_valid.csv`
- `y_test.csv`

## Model training

The model is an XGBoost regressor trained in:

- `feature_generation_and_model_training.ipynb`

The notebook uses selected and rounded hyperparameters from a prior Optuna-based search. The full Optuna search is not shown in the final notebook.

The final model uses:

- `objective="reg:squarederror"`
- `eval_metric="rmse"`
- `learning_rate=0.01`
- `gamma=0.001`
- `n_estimators=10000`
- `early_stopping_rounds=20`
- `max_depth=8`
- `min_child_weight=3.4`
- `reg_lambda=13.4`
- `reg_alpha=0.0`
- `subsample=0.90`
- `colsample_bytree=0.73`
- `tree_method="hist"`
- `random_state=42`

Saved model artifacts:

- `logp_maccs_xgb_pipeline.joblib` - full scikit-learn pipeline with `MACCSFeaturizer` and XGBoost model
- `xgb_maccs_logp_model.joblib` - trained XGBoost model only
- `maccs_featurizer.joblib` - saved MACCS featurizer

Reported metrics from `feature_generation_and_model_training.ipynb`:

| Dataset | RMSE | MAE | R2 |
| --- | ---: | ---: | ---: |
| Train | 0.372 | 0.227 | 0.957 |
| Validation | 0.705 | 0.502 | 0.840 |
| Test | 0.704 | 0.491 | 0.840 |

These metrics should be treated as a check on the educational workflow, not as evidence of production-level model performance.

## SHAP interpretation

SHAP interpretation is performed in:

- `SHAP.ipynb`

The notebook loads:

- `xgb_maccs_logp_model.joblib`
- `logp_maccs_xgb_pipeline.joblib`
- `maccs_featurizer.joblib`
- `X_test_maccs.csv`
- `y_test.csv`

Because the model is tree-based, the notebook uses `shap.TreeExplainer`. The SHAP analysis is performed on the saved MACCS feature matrix.

The notebook reports:

- Test RMSE: 0.704
- Test MAE: 0.491
- Test R2: 0.840
- SHAP values shape: `(2761, 166)`
- Test feature matrix shape: `(2761, 166)`
- Model baseline / expected value: 2.525196

Global explanations include:

- SHAP beeswarm plot

Local explanations include:

- SHAP waterfall plot for an individual molecule

The project also includes:

- `maccs_labels.py`

This file defines `MACCS_HUMAN_LABELS` and `apply_maccs_human_labels()`, allowing SHAP plots and interpretation tables to show human-readable structural labels instead of only raw `MACCS_###` identifiers.


## Example: diazepam prediction and explanation

`SHAP.ipynb` includes a local explanation example for diazepam.

Diazepam SMILES:

```text
CN1C(=O)CN=C(c2ccccc2)c2cc(Cl)ccc21
```

The notebook compares the model prediction with a reported experimental logP value of approximately 2.82.

Notebook output:

- Predicted diazepam logP: 2.640
- Reported experimental logP: approximately 2.82
- Model baseline: 2.525
- SHAP reconstruction: 2.640

The diazepam molecular structure is displayed with RDKit in the notebook. This helps connect the molecule's structural fragments to the features shown in the SHAP waterfall explanation.

## Folder structure

```text
SHAP logP/
|-- Datasets.xlsx
|-- data_preparation.ipynb
|-- feature_generation_and_model_training.ipynb
|-- SHAP.ipynb
|-- maccs_featurizer.py
|-- maccs_labels.py
|-- sangsterlogp_P_smiles_logp.csv
|-- logp_maccs_xgb_pipeline.joblib
|-- xgb_maccs_logp_model.joblib
|-- maccs_featurizer.joblib
|-- X_train_maccs.csv
|-- X_valid_maccs.csv
|-- X_test_maccs.csv
|-- X_train_smiles.csv
|-- X_valid_smiles.csv
|-- X_test_smiles.csv
|-- y_train.csv
|-- y_valid.csv
|-- y_test.csv
```

## How to run the project

Create or activate a Python environment with the required scientific Python and cheminformatics packages installed.

Example using conda:

```bash
conda create -n shap-logp python=3.11
conda activate shap-logp
conda install -c conda-forge rdkit pandas numpy scikit-learn xgboost shap matplotlib joblib openpyxl jupyterlab
```

Then start Jupyter:

```bash
jupyter lab
```

Run the notebooks in this order:

```text
1. data_preparation.ipynb
2. feature_generation_and_model_training.ipynb
3. SHAP.ipynb
```

The saved full pipeline can also be loaded directly:

```python
import joblib

pipeline = joblib.load("logp_maccs_xgb_pipeline.joblib")

smiles = "CN1C(=O)CN=C(c2ccccc2)c2cc(Cl)ccc21"
prediction = pipeline.predict(smiles)[0]

print(prediction)
```

Because the saved pipeline depends on the custom `MACCSFeaturizer`, run this code from the project folder or make sure `maccs_featurizer.py` is importable in the Python environment.

## Main dependencies

The project uses:

- Python
- pandas
- numpy
- RDKit
- scikit-learn
- XGBoost
- SHAP
- matplotlib
- joblib
- openpyxl
- Jupyter / JupyterLab

No `requirements.txt` or environment file is currently present in the project folder.

## Notes and limitations

- This model is intended for explainability and education, not production-level logP prediction.
- The model uses a random split for the main workflow rather than a scaffold split, because the aim is an explainable demonstration rather than strict scaffold-generalization benchmarking.
- MACCS keys are interpretable, but they are still predefined binary structural keys and do not perfectly describe all chemical effects.
- SHAP explains how the trained model uses features; it does not prove true causal chemical contributions.
- The model uses MACCS fingerprints only. It does not include physicochemical descriptors, graph neural networks, or alternative fingerprints such as Morgan fingerprints.
- The hyperparameters were selected using a prior Optuna search, but the final notebook uses the selected values directly instead of reproducing the full search.
- The saved model and pipeline are tied to the helper code in this folder, especially `maccs_featurizer.py`.
