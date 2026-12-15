
import pandas as pd

from sklearn.feature_selection import SelectKBest, mutual_info_classif


def select_features(X, y, k=10):
    """Select the most informative features."""

    if not isinstance(X, pd.DataFrame):
        raise TypeError("X must be a pandas DataFrame.")

    if X.empty:
        raise ValueError("Feature dataset is empty.")

    if len(X) != len(y):
        raise ValueError("X and y must have equal number of rows.")

    k = min(k, X.shape[1])

    selector = SelectKBest(
        score_func=mutual_info_classif,
        k=k
    )

    selected_array = selector.fit_transform(X, y)

    selected_columns = X.columns[selector.get_support()]

    selected_df = pd.DataFrame(
        selected_array,
        columns=selected_columns,
        index=X.index
    )

    print("\nSelected Features:")
    print(selected_columns.tolist())

    return selected_df, selector
