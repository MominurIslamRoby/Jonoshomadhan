import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path



CURRENT_FOLDER = Path(__file__).resolve().parents[1]

EVALUATION_DIR = CURRENT_FOLDER / "evaluation"


MODEL_FILES = {
    "Naive Bayes": "naive_bayes_confusion_matrix.csv",
    "Logistic Regression": "logistic_regression_confusion_matrix.csv",
    "Linear SVM": "linear_svm_confusion_matrix.csv",
    "Random Forest": "random_forest_confusion_matrix.csv"
}



def visualize_confusion_matrices():

    print("=" * 60)
    print("JONOSHOMADHAN - CONFUSION MATRIX VISUALIZATION")
    print("=" * 60)

    for model_name, filename in MODEL_FILES.items():

        print(f"\nGenerating confusion matrix for {model_name}...")

      
        csv_path = EVALUATION_DIR / filename

        if not csv_path.exists():
            print("File not found:", csv_path)
            continue

        
        cm_df = pd.read_csv(csv_path, index_col=0)

      
        labels = cm_df.index.tolist()

        
        fig, ax = plt.subplots(figsize=(10, 8))

        
        image = ax.imshow(
            cm_df.values,
            cmap="Blues"
        )

      
        fig.colorbar(image, ax=ax, label="Number of Predictions")

        
        ax.set_xticks(range(len(labels)))
        ax.set_yticks(range(len(labels)))

        ax.set_xticklabels(
            labels,
            rotation=35,
            ha="right"
        )

        ax.set_yticklabels(labels)

       
        ax.set_xlabel("Predicted Category", fontsize=12)
        ax.set_ylabel("Actual Category", fontsize=12)

        ax.set_title(
            f"{model_name} - Confusion Matrix",
            fontsize=15,
            fontweight="bold"
        )

      
        for row in range(len(labels)):
            for col in range(len(labels)):

                value = cm_df.iloc[row, col]

                ax.text(
                    col,
                    row,
                    str(value),
                    ha="center",
                    va="center",
                    color="black",
                    fontsize=12
                )

        
        plt.tight_layout()

       
        output_path = (
            EVALUATION_DIR
            / f"{model_name.lower().replace(' ', '_')}_confusion_matrix.png"
        )

        plt.savefig(
            output_path,
            dpi=300,
            bbox_inches="tight"
        )

        print("Visualization saved:", output_path)

        
        plt.close(fig)

    print("\nAll confusion matrix visualizations completed!")



if __name__ == "__main__":
    visualize_confusion_matrices()
