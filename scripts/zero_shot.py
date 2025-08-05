import sys
import ast
import json
import pandas as pd
from transformers import pipeline

def load_taxonomy(taxonomy_file):
    with open(taxonomy_file, encoding="utf-8") as f:
        taxonomy = json.load(f)
    return taxonomy

def recursive_classification(text, taxonomy, classifier):
    # Если таксономия уже не словарь, значит листовой уровень
    if not isinstance(taxonomy, dict):
        return ""
    top_labels = list(taxonomy.keys())
    top_result = classifier(text, candidate_labels=top_labels)
    best_top = top_result['labels'][0]
    subcats = taxonomy.get(best_top)
    if subcats:
        # Если имеются подклассы, получаем их список
        if isinstance(subcats, dict):
            sub_labels = list(subcats.keys())
        elif isinstance(subcats, list):
            sub_labels = subcats
        else:
            sub_labels = []
        if sub_labels:
            sub_result = classifier(text, candidate_labels=sub_labels)
            best_sub = sub_result['labels'][0]
            # Если для выбранного подкласса еще есть вложенная таксономия – рекурсивно
            if isinstance(subcats, dict) and subcats.get(best_sub):
                deeper = recursive_classification(text, subcats[best_sub], classifier)
                # Если deeper пустое, не добавляем лишний разделитель
                return f"{best_top} > {best_sub}" if not deeper else f"{best_top} > {best_sub} > {deeper}"
            return f"{best_top} > {best_sub}"
    return best_top

def annotate_dataset(input_csv, output_csv, taxonomy_file):
    df = pd.read_csv(input_csv)
    taxonomy = load_taxonomy(taxonomy_file)
    # Инициализация zero-shot классификатора (используем медленный токенизатор)
    classifier = pipeline("zero-shot-classification", model="joeddav/xlm-roberta-large-xnli", use_fast=False)
    
    taxonomy_labels = []
    for idx, row in df.iterrows():
        # Преобразуем строку site_info в словарь
        site_info_str = row["site_info"]
        try:
            site_info = ast.literal_eval(site_info_str)
        except Exception:
            site_info = {}
        # Собираем текст для классификации из полей title и description (если заданы)
        print(f"Processing row {idx + 1}/{len(df)}")
        text_parts = []
        if site_info.get("title"):
            text_parts.append(site_info.get("title"))
        if site_info.get("description"):
            text_parts.append(site_info.get("description"))
        text = ". ".join(text_parts)
        if not text:
            taxonomy_labels.append(None)
        else:
            label = recursive_classification(text, taxonomy, classifier)
            taxonomy_labels.append(label)
    df["taxonomy_label"] = taxonomy_labels
    df.to_csv(output_csv, index=False)
    print(f"Annotated dataset saved to {output_csv}")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python scripts/zero_shot.py <input_csv> <output_csv> <taxonomy_json>")
        sys.exit(1)
    annotate_dataset(sys.argv[1], sys.argv[2], sys.argv[3])
