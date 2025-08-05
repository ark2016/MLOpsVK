import argparse
import io
import json
import numpy as np
import requests
from PIL import Image
import os


def preprocess_image(image_path):
    """Предобработка изображения для модели ViT"""
    img = Image.open(image_path).convert("RGB")
    img = img.resize((224, 224))
    img_array = np.array(img, dtype=np.float32)
    # Нормализация и перестановка осей для формата NCHW
    img_array = img_array.transpose(2, 0, 1)  # HWC -> CHW
    # Добавляем размерность батча
    img_array = np.expand_dims(img_array, axis=0)
    return img_array


def send_json_request(url, input_data, model_type="single"):
    """Отправка запроса в формате JSON"""
    headers = {"Content-Type": "application/json"}
    
    # Определяем имя входного тензора в зависимости от типа модели
    input_name = "pixel_values" if model_type == "single" else "ensemble_image"
    output_name = "logits" if model_type == "single" else "ensemble_output"
    
    input_tensor = {"name": input_name, "shape": input_data.shape, "datatype": "FP32", "data": input_data.flatten().tolist()}
    payload = {"inputs": [input_tensor], "outputs": [{"name": output_name}]}
    
    response = requests.post(url, headers=headers, data=json.dumps(payload))
    return response


def send_binary_request(url, input_data, model_type="single"):
    """Отправка запроса в бинарном формате"""
    headers = {"Content-Type": "application/octet-stream"}
    
    # Определяем имя входного тензора в зависимости от типа модели
    input_name = "pixel_values" if model_type == "single" else "ensemble_image"
    output_name = "logits" if model_type == "single" else "ensemble_output"
    
    # Преобразование в байты
    input_tensor_binary = input_data.tobytes()
    
    # Заголовки для двоичного формата
    triton_headers = {
        "Inference-Header-Content-Length": str(len(input_tensor_binary)),
        "Input-Name": input_name,
        "Input-Shape": str(list(input_data.shape)),
        "Input-Datatype": "FP32",
        "Output-Name": output_name
    }
    
    headers.update(triton_headers)
    response = requests.post(url, headers=headers, data=input_tensor_binary)
    return response


def process_response(response):
    """Обработка ответа от сервера"""
    if response.status_code != 200:
        print(f"Ошибка: {response.status_code}")
        print(response.text)
        return None
    
    result = response.json()
    if "outputs" not in result:
        print("Неверный формат ответа")
        return None
    
    # Получение логитов из ответа
    logits = np.array(result["outputs"][0]["data"], dtype=np.float32)
    logits = logits.reshape(result["outputs"][0]["shape"])
    
    # Получение топ-5 предсказаний
    top_indices = np.argsort(logits[0])[-5:][::-1]
    
    # Загрузка меток ImageNet (для примера)
    # В реальном сценарии нужно загрузить полный список из 1000 меток
    labels = ["тигр", "кот", "собака", "птица", "рыба"]  # Пример для демонстрации
    
    # Вывод результатов
    print("Результаты предсказания:")
    for i, idx in enumerate(top_indices):
        if i < len(labels):
            print(f"{i+1}. {labels[i]}: {logits[0][idx]:.4f}")
        else:
            print(f"{i+1}. Класс {idx}: {logits[0][idx]:.4f}")
    
    return logits


def save_image_formats(image_path, output_dir="./test_images"):
    """Сохранение изображения в различных форматах для тестирования"""
    try:
        os.makedirs(output_dir, exist_ok=True)
        img = Image.open(image_path).convert("RGB")
        
        formats = {
            "jpeg": "JPEG",
            "png": "PNG",
            "bmp": "BMP",
            "webp": "WEBP"
        }
        
        saved_files = []
        for ext, fmt in formats.items():
            out_path = f"{output_dir}/test_image.{ext}"
            img.save(out_path, format=fmt)
            saved_files.append(out_path)
            print(f"Сохранено изображение в формате {ext}: {out_path}")
        
        return saved_files
    except Exception as e:
        print(f"Ошибка при сохранении изображений: {e}")
        return []


def main():
    parser = argparse.ArgumentParser(description="Клиент для Triton Inference Server с моделью ViT")
    parser.add_argument("--image", required=True, help="Путь к изображению для классификации")
    parser.add_argument("--url", default="http://localhost:9900/v2/models/vit/infer", help="URL для инференса")
    parser.add_argument("--format", choices=["json", "binary"], default="json", help="Формат запроса (json или binary)")
    parser.add_argument("--model", choices=["single", "ensemble"], default="single", help="Тип модели (single или ensemble)")
    parser.add_argument("--save-formats", action="store_true", help="Сохранить тестовое изображение в разных форматах")
    
    args = parser.parse_args()
    
    # Сохранение изображения в разных форматах, если запрошено
    if args.save_formats:
        save_image_formats(args.image)
    
    # Предобработка изображения
    input_data = preprocess_image(args.image)
    
    # Модифицируем URL для ансамбля, если указано
    if args.model == "ensemble":
        args.url = args.url.replace("/vit/", "/vit_ensemble/")
    
    # Отправка запроса
    if args.format == "json":
        print(f"Отправка запроса в формате JSON к модели {args.model}...")
        response = send_json_request(args.url, input_data, args.model)
    else:
        print(f"Отправка запроса в бинарном формате к модели {args.model}...")
        response = send_binary_request(args.url, input_data, args.model)
    
    # Обработка ответа
    process_response(response)


if __name__ == "__main__":
    main() 