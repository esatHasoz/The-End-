import numpy as np
import pandas as pd


class Preprocessor:
    def __init__(self, scale=False, transform=None):
        self.scale = scale
        self.transform_name = transform

    def _tx(self, X):
        if self.transform_name == "signed_log1p":
            return np.sign(X) * np.log1p(np.abs(X))
        return X

    def fit(self, X):
        X = self._tx(self._clean(X))
        self.columns_ = list(X.columns)
        self.median_ = X.median().fillna(0.0)
        if self.scale:
            Xf = X.fillna(self.median_)
            self.mean_ = Xf.mean()
            self.std_ = Xf.std().replace(0, 1.0).fillna(1.0)
        return self

    def transform(self, X):
        X = self._tx(self._clean(X)[self.columns_]).fillna(self.median_)
        if self.scale:
            X = (X - self.mean_) / self.std_
        return X.to_numpy(dtype=np.float32)

    def fit_transform(self, X):
        return self.fit(X).transform(X)

    @staticmethod
    def _clean(X):
        return X.replace([np.inf, -np.inf], np.nan).astype(np.float32)


class LabelMap:
    def fit(self, y_train, benign):
        classes = sorted(set(map(str, y_train)))
        if benign in classes:
            classes.remove(benign)
            classes = [benign] + classes
        self.classes_ = classes
        self.index_ = {c: i for i, c in enumerate(classes)}
        self.benign_index_ = 0 if benign in self.index_ else None
        return self

    def transform(self, y):
        idx = pd.Series(y).astype(str).map(self.index_)
        if idx.isna().any():
            unknown = sorted(set(pd.Series(y).astype(str)[idx.isna()]))
            raise ValueError(f"train'de olmayan sınıflar: {unknown}")
        return idx.to_numpy(dtype=np.int32)
