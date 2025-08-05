import pandas as pd

def create_sample(input_path="data/annotated_dataset.csv", output_path="data/new_data.csv"):
    df = pd.read_csv(input_path)
    # Убираем колонки с метками, чтобы имитировать необработанные входные данные
    df = df[["url", "site_info"]].head(10)
    df.to_csv(output_path, index=False)
    print(f"Sample input saved to {output_path}")

if __name__ == "__main__":
    create_sample()
