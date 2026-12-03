import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate
)

from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)


def prepare_features(df, target_column):

    X = df.drop(columns=[target_column])
    y = df[target_column]

    X = pd.get_dummies(
        X,
        drop_first=True
    )

    return X, y


def create_model():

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

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    model = create_model()

    model.fit(
        X_train,
        y_train
    )

    predictions = model.predict(
        X_test
    )

    return {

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

    model = create_model()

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