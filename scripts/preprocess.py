import pandas as pd
import sys
import os
import requests
import json
import time
from urllib.parse import quote
from mistralai import Mistral
from dotenv import load_dotenv

def extract_text(site_info_json):
    # точно такая же, как в inference.py
    try:
        info = site_info_json
        # если строка, то распарсим
        if isinstance(info, str):
            import ast
            info = ast.literal_eval(info)
    except Exception:
        info = {}
    parts = []
    if info.get("title"):
        parts.append(info["title"])
    if info.get("description"):
        parts.append(info["description"])
    return ". ".join(parts)


def process_url(url, client, model):
    """
    Обрабатывает URL: получает Markdown из удалённого сервиса и передаёт его в LLM Mistral.
    Возвращает разобранный JSON с ключами 'title', 'description', 'features' и 'images',
    или, в случае ошибки, возвращает словарь с ключом 'raw_response'.
    """
    try:
        # Формируем URL для получения Markdown через удалённый сервис
        encoded_url = quote(url, safe='')
        md_service_url = f"https://r.jina.ai/{encoded_url}"
        response = requests.get(md_service_url, timeout=120)
        if response.status_code != 200:
            print(f"Ошибка: сервис MD {md_service_url} вернул статус {response.status_code}")
            return None
        markdown_content = response.text
    except Exception as e:
        print(f"Ошибка при вызове MD-сервиса для {url}: {e}")
        return None

    # Формирование промпта для LLM
    prompt = (
        "Проанализируй следующий сайт, представленный в формате Markdown, "
        "и извлеки структурированную информацию в виде JSON с полями: "
        "'title', 'description', 'features', 'images' без дополнтельных комментариев.\n\n"
        "Требования:\n"
        "- 'images' должен быть массивом объектов, каждый из которых содержит:\n"
        "    - 'url': ссылка на изображение\n"
        "    - 'isPhoto': булево значение true, если изображение — это фотография товара, "
        "false — если это логотип, иконка и т.п.\n"
        "- Если возможно определить, какие изображения относятся к товарам — включай только их.\n"
        "- Если это определить невозможно — включи все изображения, но обязательно укажи 'isPhoto'.\n\n"
        "Формат вывода:\n"
        "```json\n"
        "{\n"
        '  "title": "Название сайта или страницы",\n'
        '  "description": "Краткое описание содержания",\n'
        '  "features": ["характеристика 1", "характеристика 2", ...],\n'
        '  "images": [\n'
        '    {"url": "https://example.com/image1.jpg", "isPhoto": true},\n'
        '    {"url": "https://example.com/logo.png", "isPhoto": false}\n'
        "  ]\n"
        "}\n\n"
        "```\n"
        "Если какое-либо поле невозможно определить — используй null. "
        "Вот содержимое сайта в Markdown:\n\n" + markdown_content
    )

    # Вызов Mistral API и попытка парсинга JSON с повторными запросами
    try:
        time.sleep(1)
        chat_response = client.chat.complete(
            model=model,
            messages=[
                {"role": "user", "content": prompt},
            ]
        )
        result_text = chat_response.choices[0].message.content.strip().replace("```json\n", '').replace('```','')
        
        max_attempts = 3
        attempt = 1
        result_json = None
        
        while attempt <= max_attempts:
            try:
                result_json = json.loads(result_text)
                # Если JSON успешно распарсен, выходим из цикла
                break
            except json.JSONDecodeError:
                print(f"[{attempt}/{max_attempts}] JSONDecodeError для URL {url}. Отправка уточняющего запроса.")
                correction_prompt = (
                    "Ответ не является корректным JSON. "
                    "Пожалуйста, верни строго валидный JSON следующей структуры без дополнительных комментариев:\n\n"
                    "```json\n"
                    "{\n"
                    '  "title": "Название сайта или страницы",\n'
                    '  "description": "Краткое описание содержания",\n'
                    '  "features": ["характеристика 1", "характеристика 2", ...],\n'
                    '  "images": [\n'
                    '    {"url": "https://example.com/image1.jpg", "isPhoto": true},\n'
                    '    {"url": "https://example.com/logo.png", "isPhoto": false}\n'
                    "  ]\n"
                    "}\n\n"
                    "```\n"
                    "Если невозможно определить какое-либо поле — используй null. "
                    "Преобразуй следующий текст в корректный JSON с этой структурой:\n\n" + result_text
                )

                try:
                    time.sleep(1)
                    chat_response = client.chat.complete(
                        model=model,
                        messages=[
                            {"role": "user", "content": correction_prompt},
                        ]
                    )
                    result_text = chat_response.choices[0].message.content.strip().replace("```json\n", '').replace('```','')
                except Exception as e:
                    print(f"Ошибка при повторном запросе LLM для URL {url}: {e}")
                    break
                attempt += 1

        if result_json is None:
            # Если после всех попыток JSON так и не распарсился — сохраняем как raw
            result_json = {"raw_response": result_text}
        return result_json
    except Exception as e:
        print(f"Ошибка обработки URL {url}: {e}")
        return None

def main(input_path, output_path):
    load_dotenv()  # Загружаем переменные окружения из .env
    api_key = os.environ.get("MISTRAL_API_KEY")
    if not api_key:
        print("MISTRAL_API_KEY не указан в переменных окружения.")
        sys.exit(1)
        
    model = "mistral-small-latest"
    client = Mistral(api_key=api_key)

    # Чтение исходного датасета
    df = pd.read_csv(input_path)

    # Очистка: удаляем записи с отсутствующим URL и дублирующиеся записи
    df = df.dropna(subset=['url'])
    df = df.drop_duplicates(subset=['url'])

    # Подготовка резервного файла для промежуточных JSON-ов
    backup_file_path = "data/backup_site_infos.json"
    backup_data = {}  # словарь для сохранения обработанных URL и их JSON

    # Обработка каждого URL с использованием удалённого MD-сервиса и LLM
    site_infos = []
    for index, row in df.iterrows():
        url = row['url']
        print(f"Обработка URL: {url}")
        info = process_url(url, client, model)
        site_infos.append(info)
        backup_data[url] = info

        # Сохраняем промежуточный результат в файл-резервную копию после обработки каждого URL
        try:
            with open(backup_file_path, "w", encoding="utf-8") as f:
                json.dump(backup_data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Ошибка при сохранении резервной копии для URL {url}: {e}")

    # Добавляем полученную информацию в новую колонку
    df['site_info'] = site_infos

    # Сохранение обработанного датасета
    df.to_csv(output_path, index=False)
    print(f"Предобработка завершена. Обработанный датасет сохранён в {output_path}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Использование: python preprocess.py <input_csv> <output_csv>")
        sys.exit(1)
    input_csv = sys.argv[1]
    output_csv = sys.argv[2]
    main(input_csv, output_csv)
