
from datasets import load_dataset
import pandas as pd


DATASET_NAME = "neuralchemy/Prompt-injection-dataset"


def load_prompt_dataset():

    print("Loading Prompt Injection Dataset...")

    dataset = load_dataset(
        DATASET_NAME,
        "core"
    )

    train_df = dataset["train"].to_pandas()
    validation_df = dataset["validation"].to_pandas()
    test_df = dataset["test"].to_pandas()

    required_columns = {"text", "label"}

    for name, df in [
        ("train", train_df),
        ("validation", validation_df),
        ("test", test_df)
    ]:
        missing = required_columns - set(df.columns)

        if missing:
            raise ValueError(
                f"{name} dataset is missing columns: {missing}"
            )

    print("\nDataset loaded successfully!")

    print("Training samples:", len(train_df))
    print("Validation samples:", len(validation_df))
    print("Testing samples:", len(test_df))

    print("\nTraining class distribution:")
    print(train_df["label"].value_counts())

    return train_df, validation_df, test_df


if __name__ == "__main__":

    train, validation, test = load_prompt_dataset()

    print("\nSample prompts:")
    print(train[["text", "label"]].head())
