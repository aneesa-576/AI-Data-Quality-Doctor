import numpy as np
import pandas as pd

from sklearn.model_selection import (
    KFold,
    StratifiedKFold,
    cross_validate,
    train_test_split
)

from sklearn.ensemble import (
    RandomForestClassifier,
    RandomForestRegressor
)

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    precision_score,
    recall_score,
    r2_score,
    root_mean_squared_error
)


def prepare_features(df, target_column):
    valid_df = df[df[target_column].notna()].copy()

    if len(valid_df) < 5:
        raise ValueError(
            "Not enough non-missing target rows for ML evaluation."
        )

    X = valid_df.drop(columns=[target_column])
    y = valid_df[target_column]

    X = pd.get_dummies(
        X,
        drop_first=True
    )

    if X.shape[1] == 0:
        raise ValueError(
            "No usable feature columns available for ML evaluation."
        )

    return X, y


def detect_task_type(y: pd.Series) -> str:
    """Infer classification vs regression from the target series."""
    if pd.api.types.is_bool_dtype(y):
        return "classification"

    if pd.api.types.is_numeric_dtype(y):
        unique_count = y.nunique()
        if pd.api.types.is_float_dtype(y) and unique_count > 10:
            return "regression"
        if unique_count > 20:
            return "regression"

    return "classification"


def create_model(task_type: str = "classification"):
    if task_type == "regression":
        return RandomForestRegressor(
            n_estimators=100,
            random_state=42
        )

    return RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )


def evaluate_classification(
    df,
    target_column
):
    X, y = prepare_features(
        df,
        target_column
    )

    stratify_target = y if int(y.value_counts().min()) >= 2 else None

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=stratify_target
    )

    model = create_model("classification")

    model.fit(
        X_train,
        y_train
    )

    predictions = model.predict(
        X_test
    )

    return {
        "task_type": "classification",

        "accuracy": round(
            accuracy_score(
                y_test,
                predictions
            ),
            4
        ),

        "precision": round(
            precision_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            ),
            4
        ),

        "recall": round(
            recall_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            ),
            4
        ),

        "f1_score": round(
            f1_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            ),
            4
        )
    }


def evaluate_regression(df, target_column):
    X, y = prepare_features(df, target_column)
    y = pd.to_numeric(y, errors="coerce")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    model = create_model("regression")
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    return {
        "task_type": "regression",
        "r2_score": round(float(r2_score(y_test, predictions)), 4),
        "rmse": round(float(root_mean_squared_error(y_test, predictions)), 4),
        "mae": round(float(mean_absolute_error(y_test, predictions)), 4)
    }


def evaluate_model(df, target_column, task_type: str | None = None):
    _, y = prepare_features(df, target_column)
    resolved_task = task_type or detect_task_type(y)
    if resolved_task == "regression":
        return evaluate_regression(df, target_column)
    return evaluate_classification(df, target_column)


def evaluate_classification_cv(
    df,
    target_column,
    folds=5
):
    X, y = prepare_features(
        df,
        target_column
    )

    class_counts = y.value_counts()

    minimum_class_count = int(
        class_counts.min()
    )

    actual_folds = min(
        folds,
        minimum_class_count
    )

    if actual_folds < 2:

        raise ValueError(
            "Not enough samples in each target class "
            "for cross-validation."
        )

    model = create_model("classification")

    scoring = {
        "accuracy": "accuracy",
        "precision": "precision_weighted",
        "recall": "recall_weighted",
        "f1_score": "f1_weighted"
    }

    cv = StratifiedKFold(
        n_splits=actual_folds,
        shuffle=True,
        random_state=42
    )

    results = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=scoring,
        n_jobs=-1
    )

    return {
        "task_type": "classification",

        "folds": actual_folds,

        "accuracy": round(
            float(
                results[
                    "test_accuracy"
                ].mean()
            ),
            4
        ),

        "accuracy_std": round(
            float(
                results[
                    "test_accuracy"
                ].std()
            ),
            4
        ),

        "precision": round(
            float(
                results[
                    "test_precision"
                ].mean()
            ),
            4
        ),

        "precision_std": round(
            float(
                results[
                    "test_precision"
                ].std()
            ),
            4
        ),

        "recall": round(
            float(
                results[
                    "test_recall"
                ].mean()
            ),
            4
        ),

        "recall_std": round(
            float(
                results[
                    "test_recall"
                ].std()
            ),
            4
        ),

        "f1_score": round(
            float(
                results[
                    "test_f1_score"
                ].mean()
            ),
            4
        ),

        "f1_score_std": round(
            float(
                results[
                    "test_f1_score"
                ].std()
            ),
            4
        )
    }


def evaluate_regression_cv(df, target_column, folds=5):
    X, y = prepare_features(df, target_column)
    y = pd.to_numeric(y, errors="coerce")

    actual_folds = min(folds, len(y))
    if actual_folds < 2:
        raise ValueError("Not enough samples for cross-validation.")

    model = create_model("regression")
    cv = KFold(n_splits=actual_folds, shuffle=True, random_state=42)
    scoring = {
        "r2": "r2",
        "neg_rmse": "neg_root_mean_squared_error",
        "neg_mae": "neg_mean_absolute_error"
    }

    results = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=scoring,
        n_jobs=-1
    )

    rmse_scores = -np.asarray(results["test_neg_rmse"], dtype=float)
    mae_scores = -np.asarray(results["test_neg_mae"], dtype=float)

    return {
        "task_type": "regression",
        "folds": actual_folds,
        "r2_score": round(float(results["test_r2"].mean()), 4),
        "r2_score_std": round(float(results["test_r2"].std()), 4),
        "rmse": round(float(rmse_scores.mean()), 4),
        "rmse_std": round(float(rmse_scores.std()), 4),
        "mae": round(float(mae_scores.mean()), 4),
        "mae_std": round(float(mae_scores.std()), 4)
    }


def evaluate_model_cv(df, target_column, folds=5, task_type: str | None = None):
    _, y = prepare_features(df, target_column)
    resolved_task = task_type or detect_task_type(y)
    if resolved_task == "regression":
        return evaluate_regression_cv(df, target_column, folds=folds)
    return evaluate_classification_cv(df, target_column, folds=folds)