import os
from pathlib import Path

def test_required_files_exist():
    """Проверяем наличие обязательных файлов."""
    project_root = Path(__file__).parent.parent.parent
    
    # Проверяем наличие конфигурационного файла
    config_path = project_root / 'data' / 'ru_ecomm_tree_category.json'
    assert config_path.exists(), f"Файл {config_path} не найден"
    
    # Проверяем наличие основного модуля
    module_path = project_root / 'src' / 'dz5' / 'model_service.py'
    assert module_path.exists(), f"Файл {module_path} не найден"


def test_model_classes():
    """Проверяем базовую структуру классов."""
    from src.dz5.model_service import Item, PredictRequest, PredictResponse
    
    # Проверка класса Item
    item = Item(text="тест")
    assert item.text == "тест"
    
    # Проверка класса PredictRequest
    request = PredictRequest()
    assert len(request.items) == 2
    assert isinstance(request.items[0].text, str)
    
    # Проверка класса PredictResponse
    response = PredictResponse(predictions=["label1", "label2"])
    assert len(response.predictions) == 2
