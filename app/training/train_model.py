
import os
import joblib
import matplotlib.pyplot as plt

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    roc_auc_score
)

from app.training.dataset_loader import load_prompt_dataset


MODEL_DIR = "models"
EVALUATION_DIR = "evaluation"

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(EVALUATION_DIR, exist_ok=True)


def build_models():

    models = {

        "Logistic Regression": Pipeline([
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    max_features=50000,
                    sublinear_tf=True,
                    strip_accents="unicode"
                )
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=42
                )
            )
        ]),

        "Linear SVM": Pipeline([
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    max_features=50000,
                    sublinear_tf=True,
                    strip_accents="unicode"
                )
            ),
            (
                "classifier",
                LinearSVC(
                    class_weight="balanced",
                    random_state=42
                )
            )
        ])

    }

    return models


def evaluate_model(model, X_test, y_test, model_name):

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    if hasattr(model, "predict_proba"):

        scores = model.predict_proba(X_test)[:, 1]

    else:

        scores = model.decision_function(X_test)

    auc = roc_auc_score(y_test, scores)

    print(f"\n========== {model_name} ==========")

    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))
    print("ROC-AUC:", round(auc, 4))

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            target_names=["Benign", "Injection"],
            zero_division=0
        )
    )

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "roc_auc": auc,
        "predictions": predictions
    }


def save_confusion_matrix(y_test, predictions, model_name):

    cm = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    fig, ax = plt.subplots(figsize=(6, 5))

    image = ax.imshow(cm, cmap="Blues")

    ax.set_title(f"{model_name} Confusion Matrix")
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("Actual Label")

    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])

    ax.set_xticklabels(["Benign", "Injection"])
    ax.set_yticklabels(["Benign", "Injection"])

    for i in range(2):
        for j in range(2):
            ax.text(
                j, i, str(cm[i, j]),
                ha="center",
                va="center"
            )

    fig.colorbar(image, ax=ax)

    filename = (
        model_name.lower().replace(" ", "_")
        + "_confusion_matrix.png"
    )

    fig.savefig(
        os.path.join(EVALUATION_DIR, filename),
        bbox_inches="tight"
    )

    plt.close(fig)


def main():

    train_df, validation_df, test_df = (
        load_prompt_dataset()
    )

    X_train = train_df["text"].fillna("").astype(str)
    y_train = train_df["label"].astype(int)

    X_validation = (
        validation_df["text"].fillna("").astype(str)
    )
    y_validation = validation_df["label"].astype(int)

    X_test = test_df["text"].fillna("").astype(str)
    y_test = test_df["label"].astype(int)

    models = build_models()

    results = {}

    for name, model in models.items():

        print(f"\nTraining {name}...")

        model.fit(X_train, y_train)

        # Validation is kept separate from final testing.
        validation_predictions = model.predict(X_validation)

        print(
            "Validation F1:",
            round(
                f1_score(
                    y_validation,
                    validation_predictions,
                    zero_division=0
                ),
                4
            )
        )

        # Evaluate only on the untouched test split.
        metrics = evaluate_model(
            model,
            X_test,
            y_test,
            name
        )

        results[name] = metrics

        filename = (
            "logistic_regression.joblib"
            if name == "Logistic Regression"
            else "svm_model.joblib"
        )

        joblib.dump(
            model,
            os.path.join(MODEL_DIR, filename)
        )

        save_confusion_matrix(
            y_test,
            metrics["predictions"],
            name
        )

        print(f"{name} saved successfully!")

    # Model comparison chart

    metric_names = [
        "accuracy",
        "precision",
        "recall",
        "f1",
        "roc_auc"
    ]

    model_names = list(results.keys())

    values = [
        [results[m][metric] for metric in metric_names]
        for m in model_names
    ]

    x = range(len(metric_names))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    for i, name in enumerate(model_names):

        positions = [
            value + (i - 0.5) * width
            for value in x
        ]

        ax.bar(
            positions,
            values[i],
            width,
            label=name
        )

    ax.set_xticks(list(x))
    ax.set_xticklabels(metric_names)

    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Score")
    ax.set_title("PromptShield X - ML Model Comparison")

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        os.path.join(
            EVALUATION_DIR,
            "model_comparison.png"
        )
    )

    plt.close(fig)

    print("\nTraining completed successfully!")
    print("Models saved inside:", MODEL_DIR)
    print("Evaluation charts saved inside:", EVALUATION_DIR)


if __name__ == "__main__":
    main()
