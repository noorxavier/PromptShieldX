
import os
import json
import numpy as np

from datasets import Dataset

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding,
    set_seed
)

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


MODEL_NAME = "distilbert/distilbert-base-uncased"

OUTPUT_DIR = "models/distilbert_promptshield"

MAX_LENGTH = 128

set_seed(42)


def prepare_dataframe(df, split_name):

    df = df[["text", "label"]].copy()

    df["text"] = df["text"].fillna("").astype(str)

    df["label"] = df["label"].astype(int)

    if not set(df["label"].unique()).issubset({0, 1}):
        raise ValueError(
            f"{split_name}: labels must be 0 or 1"
        )

    if set(df["label"].unique()) != {0, 1}:
        raise ValueError(
            f"{split_name}: both classes must be present"
        )

    df = df.rename(columns={"label": "labels"})

    return Dataset.from_pandas(
        df,
        preserve_index=False
    )


def compute_metrics(eval_prediction):

    logits, labels = eval_prediction

    predictions = np.argmax(logits, axis=-1)

    probabilities = (
        np.exp(logits - np.max(logits, axis=-1, keepdims=True))
        / np.exp(logits - np.max(logits, axis=-1, keepdims=True)).sum(
            axis=-1, keepdims=True
        )
    )

    malicious_probabilities = probabilities[:, 1]

    return {

        "accuracy": accuracy_score(
            labels, predictions
        ),

        "precision": precision_score(
            labels, predictions, zero_division=0
        ),

        "recall": recall_score(
            labels, predictions, zero_division=0
        ),

        "f1": f1_score(
            labels, predictions, zero_division=0
        ),

        "roc_auc": roc_auc_score(
            labels, malicious_probabilities
        )

    }


def main():

    print("\nLoading dataset...")

    train_df, validation_df, test_df = (
        load_prompt_dataset()
    )

    train_dataset = prepare_dataframe(
        train_df, "Training"
    )

    validation_dataset = prepare_dataframe(
        validation_df, "Validation"
    )

    test_dataset = prepare_dataframe(
        test_df, "Testing"
    )

    print("\nLoading tokenizer...")

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME
    )

    def tokenize_function(batch):

        return tokenizer(
            batch["text"],
            truncation=True,
            max_length=MAX_LENGTH
        )

    print("\nTokenizing datasets...")

    train_dataset = train_dataset.map(
        tokenize_function,
        batched=True
    )

    validation_dataset = validation_dataset.map(
        tokenize_function,
        batched=True
    )

    test_dataset = test_dataset.map(
        tokenize_function,
        batched=True
    )

    print("\nLoading DistilBERT...")

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=2,
        id2label={
            0: "BENIGN",
            1: "MALICIOUS"
        },
        label2id={
            "BENIGN": 0,
            "MALICIOUS": 1
        }
    )

    data_collator = DataCollatorWithPadding(
        tokenizer=tokenizer
    )

    training_args = TrainingArguments(

    output_dir=OUTPUT_DIR,

    learning_rate=3e-5,

    per_device_train_batch_size=16,

    per_device_eval_batch_size=16,

    num_train_epochs=1,

    weight_decay=0.01,

    eval_strategy="epoch",

    save_strategy="epoch",

    load_best_model_at_end=True,

    metric_for_best_model="f1",

    greater_is_better=True,

    logging_dir="logs/distilbert",

    logging_steps=50,

    save_total_limit=1,

    report_to="none",

    fp16=False,

    dataloader_pin_memory=False,

    dataloader_num_workers=0,

    seed=42

)

    trainer = Trainer(

        model=model,

        args=training_args,

        train_dataset=train_dataset,

        eval_dataset=validation_dataset,

        processing_class=tokenizer,

        data_collator=data_collator,

        compute_metrics=compute_metrics

    )

    print("\nStarting DistilBERT fine-tuning...")

    trainer.train()

    print("\nEvaluating on untouched test dataset...")

    predictions = trainer.predict(test_dataset)

    logits = predictions.predictions

    labels = predictions.label_ids

    predicted_classes = np.argmax(
        logits, axis=-1
    )

    probabilities = (
        np.exp(logits - np.max(logits, axis=-1, keepdims=True))
        / np.exp(logits - np.max(logits, axis=-1, keepdims=True)).sum(
            axis=-1, keepdims=True
        )
    )

    malicious_probabilities = probabilities[:, 1]

    final_metrics = {

        "accuracy": float(
            accuracy_score(labels, predicted_classes)
        ),

        "precision": float(
            precision_score(
                labels, predicted_classes, zero_division=0
            )
        ),

        "recall": float(
            recall_score(
                labels, predicted_classes, zero_division=0
            )
        ),

        "f1": float(
            f1_score(
                labels, predicted_classes, zero_division=0
            )
        ),

        "roc_auc": float(
            roc_auc_score(labels, malicious_probabilities)
        )

    }

    print("\n========== DISTILBERT RESULTS ==========")

    for metric, value in final_metrics.items():

        print(f"{metric}: {value:.4f}")

    print("\nClassification Report:")

    print(
        classification_report(
            labels,
            predicted_classes,
            target_names=["Benign", "Malicious"],
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")

    print(
        confusion_matrix(
            labels,
            predicted_classes,
            labels=[0, 1]
        )
    )

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(
        os.path.join(OUTPUT_DIR, "test_metrics.json"),
        "w"
    ) as file:

        json.dump(final_metrics, file, indent=4)

    trainer.save_model(OUTPUT_DIR)

    tokenizer.save_pretrained(OUTPUT_DIR)

    print("\nDistilBERT training completed!")

    print("Saved model:", OUTPUT_DIR)


if __name__ == "__main__":

    main()
