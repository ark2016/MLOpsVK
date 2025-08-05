import sys
import pandas as pd
import ast
import joblib
from sklearn.metrics import accuracy_score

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

def main(input_csv, model_path, output_csv):
    df = pd.read_csv(input_csv)
    df = df.dropna(subset=["taxonomy_label"])
    df["text"] = df["site_info"].apply(extract_text)
    
    X = df["text"]
    y_true = df["taxonomy_label"]
    
    data = joblib.load(model_path)
    clf = data["model"]
    le = data["label_encoder"]
    
    y_pred_encoded = clf.predict(X)
    y_pred = le.inverse_transform(y_pred_encoded)
    
    acc = accuracy_score(y_true, y_pred)
    print(f"Validation accuracy: {acc}")
    
    df["y_true"] = y_true
    df["y_pred"] = y_pred
    df.to_csv(output_csv, index=False)
    print(f"Validation results saved to {output_csv}")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python scripts/validate.py <input_csv> <model_path> <output_csv>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
