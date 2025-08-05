import sys
import pandas as pd
import ast
import mlflow.pyfunc
# from validate import extract_text

def extract_text(site_info_str):
    try:
        info = ast.literal_eval(site_info_str)
    except Exception:
        info = {}
    parts = []
    if info.get("title"):
        parts.append(info.get("title"))
    if info.get("description"):
        parts.append(info.get("description"))
    return ". ".join(parts)

def main(input_file, output_file):
    # здесь модель загружается из MLflow Model Registry
    model_uri = "models:/MyModel/Production"
    
    # Загрузка модели из MLflow
    model = mlflow.pyfunc.load_model(model_uri)
    
    # Чтение входного CSV с колонками "url" и "site_info"
    df = pd.read_csv(input_file)
    
    # Извлечение текста из site_info для предсказания
    df["text"] = df["site_info"].apply(extract_text)
    
    # Прогон данных через модель: модель ожидает список строк
    predictions = model.predict(df["text"].tolist())
    
    # Сохранение результатов: url и предсказание
    df["prediction"] = predictions
    df[["url", "prediction"]].to_csv(output_file, index=False)
    print(f"Predictions saved to {output_file}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python inference.py <input_file> <output_file>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
