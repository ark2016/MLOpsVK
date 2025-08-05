import requests
import json
import numpy as np

def test_json_inference():
    """Тестирование инференса с использованием JSON запроса"""
    # Создаем тестовые данные - нулевой тензор
    input_data = np.zeros((1, 3, 224, 224), dtype=np.float32)
    
    # Формируем JSON запрос
    payload = {
        "inputs": [
            {
                "name": "pixel_values",
                "shape": input_data.shape,
                "datatype": "FP32",
                "data": input_data.flatten().tolist()
            }
        ],
        "outputs": [
            {
                "name": "logits"
            }
        ]
    }
    
    # Отправляем запрос
    url = "http://localhost:9900/v2/models/vit.onnxruntime_onnx/infer"
    headers = {"Content-Type": "application/json"}
    
    print(f"Отправка JSON запроса на {url}")
    response = requests.post(url, headers=headers, data=json.dumps(payload))
    
    # Выводим результат
    print(f"Статус ответа: {response.status_code}")
    if response.status_code == 200:
        print("Инференс успешно выполнен!")
        result = response.json()
        # Выводим первые 5 значений из результата
        output_data = np.array(result["outputs"][0]["data"])
        print(f"Размер выхода: {len(output_data)}")
        print(f"Первые 5 значений: {output_data[:5]}")
    else:
        print(f"Ошибка: {response.text}")
    
    return response.status_code == 200

def test_binary_inference():
    """Тестирование инференса с использованием бинарного запроса"""
    try:
        # Создаем тестовые данные - нулевой тензор
        input_data = np.zeros((1, 3, 224, 224), dtype=np.float32)
        
        # Формируем бинарный запрос согласно документации Triton
        # https://github.com/triton-inference-server/server/blob/main/docs/protocol/extension_binary_data.md
        
        # Создаем JSON-запрос для получения структуры
        json_request = {
            "inputs": [
                {
                    "name": "pixel_values",
                    "shape": input_data.shape,
                    "datatype": "FP32",
                    "parameters": {
                        "binary_data_size": input_data.nbytes
                    }
                }
            ],
            "outputs": [
                {
                    "name": "logits"
                }
            ]
        }
        
        # Преобразуем JSON-часть в байты
        json_bytes = json.dumps(json_request).encode('utf-8')
        
        # Преобразуем входные данные в байты
        input_bytes = input_data.tobytes()
        
        # Комбинируем их вместе
        binary_data = json_bytes + input_bytes
        
        # Отправляем запрос
        url = "http://localhost:9900/v2/models/vit.onnxruntime_onnx/infer"
        headers = {
            "Content-Type": "application/vnd.triton.inference-server.binary-tensor-data+json"
        }
        
        print(f"Отправка бинарного запроса на {url}")
        response = requests.post(url, headers=headers, data=binary_data)
        
        # Выводим результат
        print(f"Статус ответа: {response.status_code}")
        if response.status_code == 200:
            print("Бинарный инференс успешно выполнен!")
            result = response.json()
            # Выводим первые 5 значений из результата
            output_data = np.array(result["outputs"][0]["data"])
            print(f"Размер выхода: {len(output_data)}")
            print(f"Первые 5 значений: {output_data[:5]}")
        else:
            print(f"Ошибка: {response.text}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"Ошибка при выполнении бинарного инференса: {e}")
        return False

def test_ensemble_inference():
    """Тестирование инференса с использованием ансамбля моделей"""
    # Создаем тестовые данные - нулевой тензор
    input_data = np.zeros((1, 3, 224, 224), dtype=np.float32)
    
    # Формируем JSON запрос
    payload = {
        "inputs": [
            {
                "name": "ensemble_image",
                "shape": input_data.shape,
                "datatype": "FP32",
                "data": input_data.flatten().tolist()
            }
        ],
        "outputs": [
            {
                "name": "ensemble_output"
            }
        ]
    }
    
    # Отправляем запрос
    url = "http://localhost:9900/v2/models/vit_ensemble.ensemble/infer"
    headers = {"Content-Type": "application/json"}
    
    print(f"Отправка запроса к ансамблю на {url}")
    response = requests.post(url, headers=headers, data=json.dumps(payload))
    
    # Выводим результат
    print(f"Статус ответа: {response.status_code}")
    if response.status_code == 200:
        print("Инференс ансамбля успешно выполнен!")
        result = response.json()
        # Выводим первые 5 значений из результата
        output_data = np.array(result["outputs"][0]["data"])
        print(f"Размер выхода: {len(output_data)}")
        print(f"Первые 5 значений: {output_data[:5]}")
    else:
        print(f"Ошибка: {response.text}")
    
    return response.status_code == 200

if __name__ == "__main__":
    print("=== Тестирование инференса в Triton Inference Server ===")
    
    print("\n1. Тестирование JSON инференса")
    json_success = test_json_inference()
    
    print("\n2. Тестирование бинарного инференса")
    binary_success = test_binary_inference()
    
    print("\n3. Тестирование ансамбля моделей")
    ensemble_success = test_ensemble_inference()
    
    print("\n=== Сводка результатов тестирования ===")
    print(f"JSON инференс: {'✅ Успешно' if json_success else '❌ Не удалось'}")
    print(f"Бинарный инференс: {'✅ Успешно' if binary_success else '❌ Не удалось'}")
    print(f"Инференс ансамбля: {'✅ Успешно' if ensemble_success else '❌ Не удалось'}")
    
    if json_success and binary_success and ensemble_success:
        print("\n✅ Все тесты успешно пройдены!")
    else:
        print("\n❌ Не все тесты пройдены успешно.") 