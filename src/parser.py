import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import os


def parse_product_info(url):
    """
    Парсит фото, описание и название товара по URL.

    Аргументы:
        url (str): Ссылка на страницу товара.

    Возвращает:
        dict: Словарь с названием, описанием и ссылкой на фото (или путь к сохранённому фото).
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        title = soup.find('h1') or soup.find(class_='product-title') or soup.find(class_='title')
        title_text = title.get_text(strip=True) if title else "Название не найдено"

        description = soup.find(class_='description') or soup.find(class_='product-description') or soup.find('p')
        description_text = description.get_text(strip=True) if description else "Описание не найдено"

        image = soup.find(class_='product-image') or soup.find('img')
        image_url = image['src'] if image and 'src' in image.attrs else None

        if image_url and not image_url.startswith('http'):
            parsed_url = urlparse(url)
            image_url = f"{parsed_url.scheme}://{parsed_url.netloc}{image_url}"

        image_path = None
        if image_url:
            image_response = requests.get(image_url, headers=headers, timeout=10)
            if image_response.status_code == 200:
                image_filename = os.path.basename(urlparse(image_url).path) or f"product_{title_text[:10]}.jpg"
                image_path = f"images/{image_filename}"
                os.makedirs('images', exist_ok=True)
                with open(image_path, 'wb') as f:
                    f.write(image_response.content)

        return {
            'title': title_text,
            'description': description_text,
            'image_url': image_url,
            'image_path': image_path if image_path else "Фото не сохранено"
        }

    except requests.RequestException as e:
        return {'error': f"Ошибка загрузки страницы: {e}"}
    except Exception as e:
        return {'error': f"Ошибка парсинга: {e}"}