```
PS C:\programming\VK\mlops_project_a.lebedev> git ls-files
.dvc/.gitignore
.dvc/config
.dvcignore
.gitignore
README.md
data/.gitignore
data/labeled_dataset.dvc
data/mlops_url_dataset.csv.dvc
data/new_data.csv.dvc
data/ru_ecomm_tree_category.json.dvc
data/site_infos_backup.json.dvc
data/urls.json.dvc
data/urls_hw3.parquet.dvc
docker_compose/Dockerfile_mlflow
docker_compose/docker-compose.yml
docker_compose/requirements.txt
dvc.lock
dvc.yaml
models/.gitignore
notebooks/.gitignore
notebooks/eda_notebook_dz1.ipynb.dvc
notebooks/eda_notebook_dz3.ipynb.dvc
notebooks/eda_notebook_dz4.ipynb.dvc
requirements.txt
results/.gitignore
scripts/create_new_data.py
scripts/inference.py
scripts/preprocess.py
scripts/train.py
scripts/validate.py
scripts/zero_shot.py
setup.py
src/__init__.py
src/dz3/Dockerfile
src/dz3/app.py
src/dz3/data_loader.py
src/dz3/search.py
src/dz5/Dockerfile.business
src/dz5/Dockerfile.model
src/dz5/business_service.py
src/dz5/curl_requests.sh
src/dz5/model_service.py
src/load_to_S3.ipynb
src/load_to_S3.py
src/new_labeling_intarface_taxonomy.py
src/new_labeling_interface.py
src/parser.py
PS C:\programming\VK\mlops_project_a.lebedev> 
```

## src
#### /load_to_S3.py

```
import pandas as pd
import json
import boto3
from io import BytesIO


# Читаем CSV-файл
url_df = pd.read_csv(r'..\data\mlops_url_dataset.csv')

# Преобразуем DataFrame в JSON
json_data = url_df.to_json(orient='records', force_ascii=False, indent=4)

# Сохраняем JSON в файл (если нужно)
with open("urls.json", "w", encoding="utf-8") as f:
    f.write(json_data)

# Вывод JSON для проверки
print(json_data)
# Настройки MinIO (замени на свои)
minio_config = {
    "endpoint_url": "http://localhost:9000",  # Адрес MinIO
    "aws_access_key_id": "38bC9BH58N7BY69687Dy",  # Ваш ключ доступа
    "aws_secret_access_key": "TGG9YTo1DSmTdpgUgjcaptSoOdJAO8ix1Ytk8Tmb",  # Ваш секретный ключ
}

# Создаем сессию с MinIO
s3_client = boto3.client("s3", **minio_config)

# Указываем название бакета и объекта
bucket_name = "labelstudio-input"
object_name = "urls.json"

# Загружаем JSON в MinIO
s3_client.put_object(Bucket=bucket_name, Key=object_name, Body=json_data, ContentType="application/json")

print(f"Файл {object_name} загружен в бакет {bucket_name}")

```

#### /new_labeling_intarface_taxonomy.py

```
import xml.etree.ElementTree as ET

# Ваш текущий XML
xml_string = """<View>
  <HyperText name="url" value="&lt;a href='$url'&gt;$url&lt;/a&gt;"/>
  <Choices name="taxonomy" toName="url" choice="single">
  <Choice value="Красота и уход > Уход за лицом"/>
  <Choice value="Красота и уход > Уход за волосами"/>
  <Choice value="Красота и уход > Средства по уходу за телом"/>
  <Choice value="Красота и уход > Личная гигиена"/>
  <Choice value="Красота и уход > Макияж"/>
  <Choice value="Красота и уход > Маникюр и педикюр"/>
  <Choice value="Красота и уход > Парфюмерия"/>
  <Choice value="Красота и уход > Подарочные наборы косметики и парфюмерии"/>
  <Choice value="Красота и уход > Косметические приборы"/>
  <Choice value="Хобби и увлечения > Антиквариат и коллекционирование"/>
  <Choice value="Хобби и увлечения > Моделизм"/>
  <Choice value="Хобби и увлечения > Музыкальные инструменты"/>
  <Choice value="Хобби и увлечения > Прикладное искусство"/>
  <Choice value="Хобби и увлечения > Поделки и рукоделие"/>
  <Choice value="Хобби и увлечения > Игры и головоломки"/>
  <Choice value="Хобби и увлечения > Прочие хобби и увлечения"/>
  <Choice value="Недвижимость > Продажа жилой недвижимости"/>
  <Choice value="Недвижимость > Аренда жилой недвижимости"/>
  <Choice value="Недвижимость > Коммерческая недвижимость"/>
  <Choice value="Оборудование для бизнеса"/>
  <Choice value="Здоровье > Лекарственные средства"/>
  <Choice value="Здоровье > Витамины и БАДы"/>
  <Choice value="Здоровье > Медицинские приборы"/>
  <Choice value="Здоровье > Оптика"/>
  <Choice value="Здоровье > Лечебно-косметические средства"/>
  <Choice value="Здоровье > Ортопедические изделия"/>
  <Choice value="Здоровье > Изделия медицинского назначения"/>
  <Choice value="Здоровье > Медицинские услуги"/>
  <Choice value="Детские товары > Спортивные товары и активный отдых"/>
  <Choice value="Детские товары > Прогулки и путешествия"/>
  <Choice value="Детские товары > Товары для мам и малышей"/>
  <Choice value="Детские товары > Детское питание"/>
  <Choice value="Детские товары > Детская одежда"/>
  <Choice value="Детские товары > Детская обувь"/>
  <Choice value="Детские товары > Детские игрушки"/>
  <Choice value="Детские товары > Детская комната"/>
  <Choice value="Детские товары > Детские аксессуары"/>
  <Choice value="Детские товары > Хобби и творчество"/>
  <Choice value="Строительство и ремонт > Умный дом и безопасность"/>
  <Choice value="Строительство и ремонт > Средства индивидуальной защиты"/>
  <Choice value="Строительство и ремонт > Инструменты"/>
  <Choice value="Строительство и ремонт > Сварочное оборудование"/>
  <Choice value="Строительство и ремонт > Компрессоры и пневмоинструмент"/>
  <Choice value="Строительство и ремонт > Строительное и складское оборудование"/>
  <Choice value="Строительство и ремонт > Сантехника"/>
  <Choice value="Строительство и ремонт > Отопительное оборудование"/>
  <Choice value="Строительство и ремонт > Водоснабжение"/>
  <Choice value="Строительство и ремонт > Вентиляционное оборудование"/>
  <Choice value="Строительство и ремонт > Электрика"/>
  <Choice value="Строительство и ремонт > Крепеж и фурнитура"/>
  <Choice value="Строительство и ремонт > Отделочные материалы"/>
  <Choice value="Строительство и ремонт > Лакокрасочные материалы"/>
  <Choice value="Строительство и ремонт > Строительные материалы"/>
  <Choice value="Строительство и ремонт > Сухие строительные смеси"/>
  <Choice value="Строительство и ремонт > Двери, окна и лестницы"/>
  <Choice value="Строительство и ремонт > Печи для дома, бани, сауны и комплектующие"/>
  <Choice value="Строительство и ремонт > Услуги ремонта и отделки квартир и домов"/>
  <Choice value="Ювелирные изделия и часы > Кольца"/>
  <Choice value="Ювелирные изделия и часы > Серьги"/>
  <Choice value="Ювелирные изделия и часы > Браслеты"/>
  <Choice value="Ювелирные изделия и часы > Цепочки"/>
  <Choice value="Ювелирные изделия и часы > Колье"/>
  <Choice value="Ювелирные изделия и часы > Прочие ювелирные изделия"/>
  <Choice value="Сад и огород > Товары для бани и сауны"/>
  <Choice value="Сад и огород > Новогодние товары"/>
  <Choice value="Сад и огород > Садовая техника"/>
  <Choice value="Сад и огород > Семена, удобрения и уход за растениями"/>
  <Choice value="Сад и огород > Газонокосилки, триммеры и снегоуборочная техника"/>
  <Choice value="Сад и огород > Садовый инвентарь"/>
  <Choice value="Сад и огород > Бассейны и аксессуары"/>
  <Choice value="Сад и огород > Водоснабжение и полив садового участка"/>
  <Choice value="Сад и огород > Мебель для сада"/>
  <Choice value="Сад и огород > Обустройство дачи и сада"/>
  <Choice value="Сад и огород > Грили и мангалы"/>
  <Choice value="Сад и огород > Товары для летнего отдыха"/>
  <Choice value="Сад и огород > Декор для сада"/>
  <Choice value="Сад и огород > Услуги ландшафтного дизайна"/>
  <Choice value="Зоотовары > Товары для кошек"/>
  <Choice value="Зоотовары > Товары для собак"/>
  <Choice value="Зоотовары > Товары для прочих животных"/>
  <Choice value="Зоотовары > Прочие товары и инструменты для животных"/>
  <Choice value="Зоотовары > Ветеринарные услуги"/>
  <Choice value="Услуги"/>
  <Choice value="Бытовая техника > Мелкая техника для кухни"/>
  <Choice value="Бытовая техника > Крупная техника для кухни"/>
  <Choice value="Бытовая техника > Встраиваемая техника"/>
  <Choice value="Бытовая техника > Техника для дома"/>
  <Choice value="Бытовая техника > Техника для красоты и здоровья"/>
  <Choice value="Бытовая техника > Климатическая техника"/>
  <Choice value="Бытовая техника > Ремонт и установка бытовой техники"/>
  <Choice value="Цветы и подарки > Подарки и подарочные сертификаты"/>
  <Choice value="Цветы и подарки > Товары для праздников и вечеринок"/>
  <Choice value="Цветы и подарки > Цветы"/>
  <Choice value="Мебель > Мягкая мебель"/>
  <Choice value="Мебель > Кровати и матрасы"/>
  <Choice value="Мебель > Столы и стулья"/>
  <Choice value="Мебель > Мебель для хранения"/>
  <Choice value="Мебель > Кухонные гарнитуры и модули"/>
  <Choice value="Мебель > Офисная мебель"/>
  <Choice value="Мебель > Зеркала и стекла"/>
  <Choice value="Мебель > Мебель для ванной"/>
  <Choice value="Мебель > Камины, печи и аксессуары"/>
  <Choice value="Мебель > Мебель для геймеров"/>
  <Choice value="Мебель > Комплектующие и фурнитура для мебели"/>
  <Choice value="Мебель > Услуги по сборке мебели"/>
  <Choice value="Транспорт > Покупка и продажа авто"/>
  <Choice value="Транспорт > Автотовары и запчасти > Автозапчасти"/>
  <Choice value="Транспорт > Автотовары и запчасти > Шины и диски"/>
  <Choice value="Транспорт > Автотовары и запчасти > Масла и технические жидкости"/>
  <Choice value="Транспорт > Автотовары и запчасти > Автоэлектроника"/>
  <Choice value="Транспорт > Автотовары и запчасти > Автокосметика и автохимия"/>
  <Choice value="Транспорт > Автотовары и запчасти > Автосвет"/>
  <Choice value="Транспорт > Автотовары и запчасти > Тюнинг и аксессуары для авто"/>
  <Choice value="Транспорт > Автотовары и запчасти > Автоинструмент"/>
  <Choice value="Транспорт > Автотовары и запчасти > Аккумуляторы и зарядные устройства"/>
  <Choice value="Транспорт > Услуги для авто"/>
  <Choice value="Транспорт > Аренда авто"/>
  <Choice value="Транспорт > Спецтехника"/>
  <Choice value="Транспорт > Водный транспорт"/>
  <Choice value="Транспорт > Мотоциклы и мопеды"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Куртки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Пальто и дубленки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Плащи и тренчи"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Парки и пуховики"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Утепленные жилетки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Шубы"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Толстовки и свитшоты"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Джемперы и кардиганы"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Джинсы"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Брюки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Блузы и рубашки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Жакеты и жилеты"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Костюмы"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Футболки, майки и топы"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Носки, чулки, колготки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Домашняя одежда"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Комбинезоны"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Нижнее белье"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Платья, юбки и сарафаны"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Купальники"/>
  <Choice value="Одежда, обувь и аксессуары > Женская одежда > Шорты"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Куртки"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Утепленные жилетки"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Плащи и тренчи"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Парки и пуховики"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Пальто и дубленки"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Джинсы"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Футболки и поло"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Толстовки и свитшоты"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Брюки"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Нижнее белье"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Джемперы и кардиганы"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Рубашки"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Костюмы, пиджаки и жилеты"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Шорты"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская одежда > Домашняя одежда"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Ботинки и полуботинки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Кеды, кроссовки и слипоны"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Туфли"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Сапоги и полусапоги"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Резиновые сапоги и акваобувь"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Сноубутсы"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Домашние тапочки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Ботильоны"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Лоферы"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Мокасины и топсайдеры"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Балетки"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Босоножки и сандалии"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Сабо"/>
  <Choice value="Одежда, обувь и аксессуары > Женская обувь > Шлепанцы"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Ботинки и полуботинки"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Кеды, кроссовки и слипоны"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Туфли"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Лоферы"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Резиновые сапоги и акваобувь"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Мокасины и топсайдеры"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Сапоги"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Домашние тапочки"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Шлепанцы"/>
  <Choice value="Одежда, обувь и аксессуары > Мужская обувь > Сандалии"/>
  <Choice value="Одежда, обувь и аксессуары > Аксессуары для обуви"/>
  <Choice value="Одежда, обувь и аксессуары > Аксессуары"/>
  <Choice value="Одежда, обувь и аксессуары > Спортивная одежда и обувь"/>
  <Choice value="Одежда, обувь и аксессуары > Сумки и рюкзаки"/>
  <Choice value="Одежда, обувь и аксессуары > Багаж и аксессуары для путешествий"/>
  <Choice value="Одежда, обувь и аксессуары > Спец одежда и обувь"/>
  <Choice value="Одежда, обувь и аксессуары > Карнавальные и праздничные костюмы"/>
  <Choice value="Товары для дома > Посуда и кухонные принадлежности"/>
  <Choice value="Товары для дома > Текстиль для дома"/>
  <Choice value="Товары для дома > Декор окна"/>
  <Choice value="Товары для дома > Освещение"/>
  <Choice value="Товары для дома > Декор интерьера"/>
  <Choice value="Товары для дома > Растения, цветы, аксессуары"/>
  <Choice value="Товары для дома > Хозяйственные товары"/>
  <Choice value="Товары для дома > Товары для хранения"/>
  <Choice value="Товары для дома > Товары для ванной комнаты"/>
  <Choice value="Товары для дома > Бытовая химия и товары для уборки"/>
  <Choice value="Товары для дома > Религиозные товары"/>
  <Choice value="Книги и канцелярия > Товары для школы"/>
  <Choice value="Книги и канцелярия > Книги"/>
  <Choice value="Книги и канцелярия > Канцелярия"/>
  <Choice value="Спорт и активный отдых > Зимние виды спорта"/>
  <Choice value="Спорт и активный отдых > Спортивное питание"/>
  <Choice value="Спорт и активный отдых > Тренажеры и фитнес"/>
  <Choice value="Спорт и активный отдых > Массажное оборудование"/>
  <Choice value="Спорт и активный отдых > Товары для туризма"/>
  <Choice value="Спорт и активный отдых > Товары для охоты и рыбалки"/>
  <Choice value="Спорт и активный отдых > Велоспорт"/>
  <Choice value="Спорт и активный отдых > Самокаты, скейтборды, электротранспорт"/>
  <Choice value="Спорт и активный отдых > Водные виды спорта"/>
  <Choice value="Спорт и активный отдых > Командные виды спорта"/>
  <Choice value="Спорт и активный отдых > Прочие виды спорта"/>
  <Choice value="Спорт и активный отдых > Бокс и боевые искусства"/>
  <Choice value="Спорт и активный отдых > Рюкзаки и спортивные сумки"/>
  <Choice value="Электроника > Мобильные телефоны и аксессуары"/>
  <Choice value="Электроника > Компьютеры и комплектующие"/>
  <Choice value="Электроника > Телевизоры и аксессуары"/>
  <Choice value="Электроника > Ноутбуки и аксессуары"/>
  <Choice value="Электроника > Игровые приставки"/>
  <Choice value="Электроника > Наушники и аксессуары"/>
  <Choice value="Электроника > Портативная аккустика"/>
  <Choice value="Электроника > Видеоигры"/>
  <Choice value="Электроника > Умные часы и браслеты"/>
  <Choice value="Электроника > Аудио и видео"/>
  <Choice value="Электроника > Планшеты и электронные книги"/>
  <Choice value="Электроника > Офисная техника"/>
  <Choice value="Электроника > Сетевое оборудование"/>
  <Choice value="Электроника > Фото- и видеокамеры"/>
  <Choice value="Электроника > Аксессуары для электроники"/>
  <Choice value="Продукты питания > Фрукты, ягоды и овощи"/>
  <Choice value="Продукты питания > Бакалея, консервация"/>
  <Choice value="Продукты питания > Молочные продукты, сыр и яйца"/>
  <Choice value="Продукты питания > Замороженные продукты"/>
  <Choice value="Продукты питания > Рыба и морепродукты"/>
  <Choice value="Продукты питания > Мясная гастрономия"/>
  <Choice value="Продукты питания > Мясо и птица"/>
  <Choice value="Продукты питания > Готовая кулинария"/>
  <Choice value="Продукты питания > Алкоголь"/>
  <Choice value="Продукты питания > Чай, кофе, какао"/>
  <Choice value="Продукты питания > Сладости"/>
  <Choice value="Продукты питания > Хлеб и хлебобулочные изделия"/>
  <Choice value="Продукты питания > Чипсы, сухарики, снэки"/>
  <Choice value="Продукты питания > Продукты для здорового питания"/>
  <Choice value="Продукты питания > Напитки"/>
  <Choice value="Путешествия > Авиа билеты"/>
  <Choice value="Путешествия > Ж/д билеты"/>
  <Choice value="Путешествия > Морские и речные круизы"/>
  <Choice value="Путешествия > Отели"/>
  <Choice value="Путешествия > Туры по России"/>
  <Choice value="Путешествия > Зарубежные туры"/>
  <Choice value="Путешествия > Туры выходного дня"/>
  <Choice value="Путешествия > Базы отдыха"/>
</Choices>
  <TextArea name="picture_url" toName="url" required="true" placeholder="Введите URL картинки"/>
  <TextArea name="product_text" toName="url" required="true" placeholder="Введите описание товара"/>
</View>"""

# Парсинг XML
root = ET.fromstring(xml_string)
paths = [choice.get("value") for choice in root.findall(".//Choices/Choice")]

# Построение дерева
def build_tree(paths):
    tree = {}
    for path in paths:
        parts = path.split(" > ")
        current = tree
        for part in parts:
            if part not in current:
                current[part] = {}
            current = current[part]
    return tree

# Генерация XML для Taxonomy
def generate_xml(tree, indent=0):
    xml = ""
    for key, subtree in sorted(tree.items()):
        xml += "  " * indent + f'<Choice value="{key}"'
        if subtree:
            xml += ">\n" + generate_xml(subtree, indent + 1) + "  " * indent + "</Choice>\n"
        else:
            xml += "/>\n"
    return xml

tree = build_tree(paths)
taxonomy_xml = '<Taxonomy name="taxonomy" toName="url" choice="single">\n' + generate_xml(tree, 1) + '</Taxonomy>'

# Замена Choices на Taxonomy
view = root.find(".")
view.remove(view.find("Choices"))
view.append(ET.fromstring(taxonomy_xml))

# Результат
updated_xml = ET.tostring(view, encoding="unicode")
print(updated_xml)
```

#### /new_labeling_interface.py

```
import json

with open('ru_ecomm_tree_category.json', 'r', encoding='utf-8') as file:
    # Загружаем данные из файла
    json_data = json.load(file)

def get_leaf_paths(data, current_path=[]):
    """Extract all leaf category paths from the JSON."""
    leaves = []
    if isinstance(data, dict):
        for key, value in data.items():
            if value == [] or not value:  # Empty list or empty dict means it's a leaf
                leaves.append(current_path + [key])
            elif isinstance(value, dict):
                leaves.extend(get_leaf_paths(value, current_path + [key]))
            elif isinstance(value, list):
                for subcat in value:
                    leaves.append(current_path + [key, subcat])
    return leaves

# Get all leaf paths
leaf_paths = get_leaf_paths(json_data)

# Generate the <Choices> XML
choices_xml = '<Choices name="taxonomy" toName="url" choice="single">\n'
for path in leaf_paths:
    full_path = " > ".join(path)
    choices_xml += f'  <Choice value="{full_path}"/>\n'
choices_xml += '</Choices>'

# Define the full Labeling Interface XML
interface_xml = f"""
<View>
  <HyperText name="url" value="<a href='$url'>$url</a>"/>
  {choices_xml}
  <TextArea name="picture_url" toName="url" required="true" placeholder="Введите URL картинки"/>
  <TextArea name="product_text" toName="url" required="true" placeholder="Введите описание товара"/>
</View>
"""

# Output the XML (you can also save it to a file)
print(interface_xml)
```

#### /parser.py

```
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
```

#### /__init__.py

```
from .parser import parse_product_info
```

#### /dz3/app.py

```
import threading
import logging
import json
import os
import redis
from flask import Flask, request, jsonify
from search import initialize_index, search_flat_index, search_hnsw_index

app = Flask(__name__)

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Подключение к Redis (используем имя сервиса "redis" из docker-compose)
redis_host = os.environ.get("REDIS_HOST", "redis")
redis_port = int(os.environ.get("REDIS_PORT", "6379"))
redis_client = redis.Redis(host=redis_host, port=redis_port, db=0)

# Глобальная переменная, сигнализирующая о готовности индекса
index_ready = False

def init_index_background():
    global index_ready
    logger.info("Начало построения индекса...")
    try:
        # Функция инициализации индекса, которая уже построит глобальные переменные в модуле search
        initialize_index()  
        index_ready = True
        logger.info("Индекс успешно построен и готов к работе.")
    except Exception as e:
        logger.exception("Ошибка при построении индекса: %s", e)
        index_ready = False

# Запуск построения индекса в фоновом потоке (daemon)
index_thread = threading.Thread(target=init_index_background, daemon=True)
index_thread.start()

def get_cache_key(index_type, image_url):
    return f"{index_type}:{image_url}"

@app.route("/health", methods=["GET"])
def health():
    # Если индекс ещё не готов – возвращаем код 202, иначе 200
    if index_ready:
        return jsonify({"status": "OK"}), 200
    else:
        return jsonify({"status": "Initializing"}), 202

@app.route('/search/flat-index', methods=['POST'])
def flat_index():
    if not index_ready:
        return jsonify({"error": "Индекс ещё не готов. Повторите запрос позже."}), 503
    try:
        data = request.get_json()
        if not data or "url" not in data:
            return jsonify({"error": "Неверный формат запроса. Ожидается JSON с полем 'url'."}), 400
        image_url = data.get("url")
        cache_key = get_cache_key("flat", image_url)
        cached = redis_client.get(cache_key)
        if cached:
            result = json.loads(cached)
            logger.info("Возвращён результат из кэша для flat-index: %s", image_url)
        else:
            result = search_flat_index(image_url)
            redis_client.set(cache_key, json.dumps(result))
            logger.info("Результат поискового запроса flat-index сохранён в кэше: %s", image_url)
        return jsonify(result)
    except Exception as e:
        logger.exception("Ошибка в /search/flat-index: %s", e)
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500

@app.route('/search/hnsw-index', methods=['POST'])
def hnsw_index():
    if not index_ready:
        return jsonify({"error": "Индекс ещё не готов. Повторите запрос позже."}), 503
    try:
        data = request.get_json()
        if not data or "url" not in data:
            return jsonify({"error": "Неверный формат запроса. Ожидается JSON с полем 'url'."}), 400
        image_url = data.get("url")
        cache_key = get_cache_key("hnsw", image_url)
        cached = redis_client.get(cache_key)
        if cached:
            result = json.loads(cached)
            logger.info("Возвращён результат из кэша для hnsw-index: %s", image_url)
        else:
            result = search_hnsw_index(image_url)
            redis_client.set(cache_key, json.dumps(result))
            logger.info("Результат поискового запроса hnsw-index сохранён в кэше: %s", image_url)
        return jsonify(result)
    except Exception as e:
        logger.exception("Ошибка в /search/hnsw-index: %s", e)
        return jsonify({"error": "Внутренняя ошибка сервера"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

```

#### /dz3/data_loader.py

```
import os
import pandas as pd
import requests
from io import BytesIO
from PIL import Image
import torch
import clip
import numpy as np
import pickle

device = "cuda" if torch.cuda.is_available() else "cpu"

def load_image_urls(parquet_path="data/urls_hw3.parquet", limit=1000):
    """
    Загружает URL изображений из parquet‑файла и возвращает список (ограничиваем первыми limit URL).
    Путь задан относительно рабочей директории (например, /app).
    """
    df = pd.read_parquet(parquet_path)
    urls = df['local_picture'].tolist()
    return urls[:limit]

def download_image(url):
    """
    Скачивает изображение по URL и возвращает объект PIL Image.
    Если не удалось скачать, возвращает None.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return Image.open(BytesIO(response.content)).convert("RGB")
    except Exception as e:
        print(f"Ошибка при скачивании {url}: {e}")
        return None

def compute_embedding(model, preprocess, image):
    """
    Вычисляет эмбеддинг изображения через модель CLIP.
    """
    image_input = preprocess(image).unsqueeze(0).to(device)
    with torch.no_grad():
        embedding = model.encode_image(image_input)
    embedding = embedding.cpu().numpy()[0]
    # Нормализация эмбеддинга
    norm = np.linalg.norm(embedding)
    if norm > 0:
        embedding = embedding / norm
    return embedding

def build_index(parquet_path="data/urls_hw3.parquet", limit=1000, embeddings_file="embeddings.pkl"):
    """
    Строит индекс эмбеддингов для изображений:
      - Если сохранённый файл embeddings_file существует, загружает его.
      - Иначе: загружает URL, скачивает изображения, вычисляет эмбеддинги с помощью CLIP, сохраняет результат.
    """
    if os.path.exists(embeddings_file):
        print("Загружаем сохранённый индекс эмбеддингов...")
        with open(embeddings_file, "rb") as f:
            index = pickle.load(f)
        return index

    print("Построение индекса эмбеддингов...")
    # Загрузка модели CLIP (ViT-B/32)
    model, preprocess = clip.load("ViT-B/32", device=device)
    
    urls = load_image_urls(parquet_path, limit)
    index = {}
    for url in urls:
        image = download_image(url)
        if image is None:
            continue
        try:
            emb = compute_embedding(model, preprocess, image)
            index[url] = emb
        except Exception as e:
            print(f"Ошибка при вычислении эмбеддинга для {url}: {e}")
    # Сохраняем индекс на диск
    with open(embeddings_file, "wb") as f:
        pickle.dump(index, f)
    return index

```

#### /dz3/search.py

```
import numpy as np
import hnswlib
import torch
import clip
from PIL import Image
from io import BytesIO
import requests

from data_loader import build_index, download_image, compute_embedding

# Определяем устройство и загружаем модель CLIP для запросов
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)

# Загружаем или строим индекс эмбеддингов (с ограничением, например, 1000 изображений)
print("Загружаем индекс изображений...")
index_dict = build_index()  # Использует путь "data/urls_hw3.parquet"
urls = list(index_dict.keys())
embeddings = np.array(list(index_dict.values()))
dim = embeddings.shape[1]

# Построение HNSW индекса с использованием hnswlib
print("Построение HNSW индекса...")
hnsw_index = hnswlib.Index(space='cosine', dim=dim)
hnsw_index.init_index(max_elements=len(urls), ef_construction=200, M=16)
hnsw_index.add_items(embeddings, list(range(len(urls))))
hnsw_index.set_ef(50)  # Параметр для поиска

def compute_query_embedding(image_url):
    """
    Скачивает изображение по URL и вычисляет его эмбеддинг через CLIP.
    """
    image = download_image(image_url)
    if image is None:
        return None
    image_input = preprocess(image).unsqueeze(0).to(device)
    with torch.no_grad():
        embedding = model.encode_image(image_input)
    embedding = embedding.cpu().numpy()[0]
    norm = np.linalg.norm(embedding)
    if norm > 0:
        embedding = embedding / norm
    return embedding

def search_flat_index(image_url, top_k=10):
    """
    Брутфорс-поиск по всем эмбеддингам.
    """
    query_emb = compute_query_embedding(image_url)
    if query_emb is None:
        return []
    # Вычисляем косинусное сходство для всех эмбеддингов
    sims = np.dot(embeddings, query_emb)
    top_indices = np.argsort(-sims)[:top_k]
    return [urls[i] for i in top_indices]

def search_hnsw_index(image_url, top_k=10):
    """
    Поиск с использованием HNSW индекса.
    """
    query_emb = compute_query_embedding(image_url)
    if query_emb is None:
        return []
    labels, distances = hnsw_index.knn_query(query_emb, k=top_k)
    # labels[0] – индексы наиболее похожих элементов
    return [urls[i] for i in labels[0]]

def initialize_index():
    """
    Функция инициализации индекса, вызываемая при старте сервиса.
    Она просто выполняет импорт модулей, чтобы глобальные переменные (index_dict, hnsw_index, embeddings) были построены.
    """
    # Здесь инициализация уже выполнена при импортировании модуля, так что только выводим
    print("Инициализация индекса завершена.")

```

#### /dz5/business_service.py

```
import logging
import time
import os
from typing import List

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from scripts.preprocess import process_url, extract_text
from mistralai import Mistral

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("business_service")

# Проверяем наличие ключа
api_key = os.environ.get("MISTRAL_API_KEY")
if not api_key:
    raise RuntimeError("MISTRAL_API_KEY not set")

# Инициализируем Mistral
client = Mistral(api_key=api_key)

# URL вашего model_service
model_svc = os.getenv("MODEL_SERVICE_URL", "http://model_service:8001")

app = FastAPI(title="Business Logic Service")


class URLRequest(BaseModel):
    url: str = (
        "https://hoff.ru/catalog/spalnya/shkafy_dlya_spalni/shkafy_raspashnye/shkaf_shk_5_id9959543/?articul=80614984"
    )


class TextImageRequest(BaseModel):
    product_text: str = (
        "Title: Сверло по металлу Makita HSS-G 13x295мм (P-63688)\n" \
        "Description: Сверло по металлу Makita HSS-G 13x295мм (P-63688) "
        "предназначено для легированной и нелегированной стали с пределом "
        "прочности вплоть до 950 Н/мм², цветных металлов, нержавеющей стали "
        "и алюминия. Имеет угол заточки 118°. Поверхность модели полирована. "
        "Выполнено из быстрорежущей инструментальной стали методом фрезеровки."
    )
    image_urls: List[str] = [
        "https://www.tmktools.ru/thumbnail/fc/a3/7c/fca37cba912d637c1385e9e6c4c03a6b8612a931_1200_1200.jpg"
    ]


@app.post(
    "/predict_by_url",
    summary="Классификация по URL",
    response_model=dict
)
async def predict_by_url(req: URLRequest):
    """
    Предобработка данных из переданного URL, затем проксирование в модель‑сервис.
    """
    info = process_url(req.url, client, "mistral-small-latest")
    if not info:
        raise HTTPException(status_code=400, detail="Failed to fetch or parse URL")
    text = extract_text(info)

    # Вызов zero-shot сервиса — передаем {"items": [...]}
    resp = requests.post(
        f"{model_svc}/predict",
        json={"items": [{"text": text}]}
    )
    resp.raise_for_status()
    return resp.json()


@app.post(
    "/predict_by_text_image",
    summary="Классификация по тексту и изображениям",
    response_model=dict
)
async def predict_by_text_image(req: TextImageRequest):
    """
    Для каждой картинки получаем описание через Mistral Vision,
    дополняем исходный текст и отправляем в zero-shot модель.
    """
    descriptions = []
    for url in req.image_urls:
        time.sleep(1)  # чтобы не превысить rate limit

        logger.info(f"Запрашиваем описание для URL: {url}")
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Кратко опиши, что на картинке. "
                            "Твой ответ будет использован для классификации товара."
                        )
                    },
                    {"type": "image_url", "image_url": url}
                ]
            }
        ]
        chat_resp = client.chat.complete(
            model="pixtral-large-latest",
            messages=messages
        )
        desc = chat_resp.choices[0].message.content
        logger.info(f"Описание от LLM для {url}: {desc}")

        descriptions.append(desc)

    # 2) Объединяем описания и исходный текст
    combined_desc = " ".join(descriptions)
    combined_text = f"{req.product_text} {combined_desc}"

    # 3) Прокидываем в zero-shot API
    resp = requests.post(
        f"{model_svc}/predict",
        json={"items": [{"text": combined_text}]}
    )
    resp.raise_for_status()
    return resp.json()

```

#### /dz5/model_service.py

```
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from transformers import pipeline
import json

app = FastAPI(title="Zero-Shot Model Service")


# Схема одного элемента входного запроса
class Item(BaseModel):
    text: str = "Качественный увлажняющий крем для лица"


# Обёртка для всего запроса (пакет из элементов)
class PredictRequest(BaseModel):
    items: List[Item] = [
        Item(text="Качественный увлажняющий крем для лица"),
        Item(text="Тур в Италию на 7 дней")
    ]


# Ответ модели
class PredictResponse(BaseModel):
    predictions: List[str]


# Загружаем таксономию
with open("/app/ru_ecomm_tree_category.json", encoding="utf-8") as f:
    taxonomy = json.load(f)

# Инициализируем zero-shot классификатор
classifier = pipeline(
    "zero-shot-classification",
    model="joeddav/xlm-roberta-large-xnli",
    use_fast=False
)


def recursive_classification(text: str, taxonomy: dict) -> str:
    if not isinstance(taxonomy, dict):
        return ""
    top_labels = list(taxonomy.keys())
    top_res = classifier(text, candidate_labels=top_labels)
    best_top = top_res["labels"][0]
    sub = taxonomy.get(best_top)
    if sub:
        if isinstance(sub, dict):
            sub_labels = list(sub.keys())
        elif isinstance(sub, list):
            sub_labels = sub
        else:
            sub_labels = []
        if sub_labels:
            sub_res = classifier(text, candidate_labels=sub_labels)
            best_sub = sub_res["labels"][0]
            deeper = ""
            if isinstance(sub, dict) and sub.get(best_sub):
                deeper = recursive_classification(text, sub[best_sub])
            return f"{best_top} > {best_sub}" + (f" > {deeper}" if deeper else "")
    return best_top


@app.get("/health", summary="Проверка статуса сервиса")
async def health():
    if classifier:
        return {"status": "ok"}
    raise HTTPException(status_code=503, detail="Model not loaded")


@app.post("/predict", response_model=PredictResponse, summary="Zero-shot классификация текста")
async def predict(req: PredictRequest):
    """
    Принимает пакет текстов, возвращает список предсказаний.
    """
    texts = [it.text for it in req.items]
    preds = [recursive_classification(t, taxonomy) for t in texts]
    return {"predictions": preds}

```

## scripts

#### /create_new_data.py

```
import pandas as pd

def create_sample(input_path="data/annotated_dataset.csv", output_path="data/new_data.csv"):
    df = pd.read_csv(input_path)
    # Убираем колонки с метками, чтобы имитировать необработанные входные данные
    df = df[["url", "site_info"]].head(10)
    df.to_csv(output_path, index=False)
    print(f"Sample input saved to {output_path}")

if __name__ == "__main__":
    create_sample()

```

#### /inference.py

```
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

```

#### /preprocess.py

```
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

```

#### /train.py

```
import sys
import os
import pandas as pd
import ast
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import LabelEncoder
import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient
import boto3
from botocore.exceptions import ClientError

def create_bucket_if_not_exists(bucket_name, endpoint_url):
    s3 = boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"]
    )
    try:
        s3.head_bucket(Bucket=bucket_name)
        print(f"Bucket '{bucket_name}' exists.")
    except ClientError as e:
        error_code = int(e.response['Error']['Code'])
        if error_code == 404:
            s3.create_bucket(Bucket=bucket_name)
            print(f"Bucket '{bucket_name}' created.")
        else:
            raise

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

def main(input_csv, model_path):
    # Устанавливаем переменные окружения для доступа к S3 (Minio)
    os.environ["AWS_ACCESS_KEY_ID"] = "minio_admin"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "minio_password"
    # Используем localhost, так как из Windows minio доступен по localhost
    os.environ["MLFLOW_S3_ENDPOINT_URL"] = "http://localhost:9000"
    
    mlflow.set_tracking_uri("http://localhost:5001")
    
    # Перед логированием модели создаем бакет, если его нет
    create_bucket_if_not_exists("mlflow", os.environ["MLFLOW_S3_ENDPOINT_URL"])
    
    mlflow.start_run(run_name="Training - Logistic Regression")
    
    # Загружаем размеченный датасет и извлекаем текст
    df = pd.read_csv(input_csv)
    df = df.dropna(subset=["taxonomy_label"])
    df["text"] = df["site_info"].apply(extract_text)
    
    X = df["text"]
    y = df["taxonomy_label"]
    
    # Кодируем метки в числовой формат
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
   
    # Создаем pipeline: TF-IDF + логистическая регрессия (multinomial)
    clf = make_pipeline(
        TfidfVectorizer(max_features=15000),
        LogisticRegression(multi_class="multinomial", solver="lbfgs", max_iter=2000)
    )
    
    clf.fit(X, y_encoded)
    
    train_acc = clf.score(X, y_encoded)
    train_acc = clf.score(X, y_encoded)
    mlflow.log_param("model_type", "LogisticRegression_multinomial")
    mlflow.log_metric("train_accuracy", train_acc)
    
    # Пример входных данных для логирования модели
    input_example = [X.iloc[0]]
    mlflow.sklearn.log_model(clf, "model", input_example=input_example)
    
    # Сохраняем модель и энкодер
    joblib.dump({"model": clf, "label_encoder": le}, model_path)
    
    run_id = mlflow.active_run().info.run_id
    mlflow.end_run()
    
    # Автоматическая регистрация модели в MLflow Model Registry
    model_uri = f"runs:/{run_id}/model"
    client = MlflowClient()
    try:
        registered_model = mlflow.register_model(model_uri, "MyModel")
        # Переход модели в стадию Production
        client.transition_model_version_stage(
            name="MyModel",
            version=registered_model.version,
            stage="Production"
        )
        print(f"Model registered as 'MyModel' version {registered_model.version} and transitioned to Production.")
    except Exception as e:
        print(f"Model registration failed: {e}")
    
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python scripts/train.py <input_csv> <model_path>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])

```

#### /validate.py

```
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

```

#### /zero_shot.py

```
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

```

