import numpy as np
import pandas as pd

from rdkit import Chem
from rdkit.Chem import MACCSkeys

from sklearn.base import BaseEstimator, TransformerMixin


class MACCSFeaturizer(BaseEstimator, TransformerMixin):
    """
    Convert SMILES strings into MACCS key fingerprint features.

    Output:
        pandas DataFrame with columns MACCS_1 to MACCS_166.
    """

    def __init__(self, smiles_col="SMILES"):
        self.smiles_col = smiles_col
        self.feature_names_ = [f"MACCS_{i}" for i in range(1, 167)]

    def fit(self, X, y=None):
        return self

    def _extract_smiles(self, X):
        """
        Accepts:
            - dataframe with a SMILES column
            - pandas Series
            - list/tuple/array of SMILES
            - single SMILES string
        Returns:
            list of SMILES strings
        """
        if isinstance(X, pd.DataFrame):
            if self.smiles_col not in X.columns:
                raise ValueError(f"Input dataframe must contain a '{self.smiles_col}' column.")
            return X[self.smiles_col].astype(str).tolist()

        if isinstance(X, pd.Series):
            return X.astype(str).tolist()

        if isinstance(X, str):
            return [X]

        if isinstance(X, (list, tuple, np.ndarray)):
            return [str(x) for x in X]

        raise TypeError(
            "Input must be a dataframe, pandas Series, list, tuple, numpy array, or a single SMILES string."
        )

    def _canonicalize(self, smiles):
        mol = Chem.MolFromSmiles(smiles)

        if mol is None:
            return None, None

        canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
        canonical_mol = Chem.MolFromSmiles(canonical_smiles)

        return canonical_smiles, canonical_mol

    def transform(self, X):
        smiles_list = self._extract_smiles(X)

        rows = []
        invalid_smiles = []

        for i, smiles in enumerate(smiles_list):
            canonical_smiles, mol = self._canonicalize(smiles)

            if mol is None:
                invalid_smiles.append((i, smiles))
                continue

            fp = MACCSkeys.GenMACCSKeys(mol)

            # RDKit returns 167 bits where bit 0 is unused.
            # The output keeps only MACCS_1 to MACCS_166.
            arr = np.asarray(fp, dtype=np.int8)[1:]

            rows.append(arr)

        if invalid_smiles:
            raise ValueError(f"Invalid SMILES found: {invalid_smiles}")

        return pd.DataFrame(
            np.vstack(rows),
            columns=self.feature_names_
        )

    def get_feature_names_out(self, input_features=None):
        return np.array(self.feature_names_)