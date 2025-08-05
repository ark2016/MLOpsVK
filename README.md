# MLops

## dz3
Докер долго поднимается, нужно дождаться.

ping
```
Invoke-RestMethod -Method Get -Uri http://localhost:5000/health
```

test
```
Invoke-RestMethod -Method Post -Uri http://localhost:5000/search/flat-index -Headers @{ "Content-Type" = "application/json" } -Body '{"url": "https://d.mradx.net/ecomimg/000/01/5e700ea85873.jpeg"}'
```
```
Invoke-RestMethod -Method Post -Uri http://localhost:5000/search/hnsw-index -Headers @{ "Content-Type" = "application/json" } -Body '{"url": "https://d.mradx.net/ecomimg/000/01/5e700ea85873.jpeg"}'
```

## dz4 
output of preprocessing
`URL -> JSON`
```
https://mnogosna.ru/tipy-matrasov/proizvoditeli/luntek/micro-lk/matras-luntek-medium-hard-micro/140x180/
```
```json
{
  "title": "Матрас Luntek Medium Hard Micro v2",
  "description": "Матрас Luntek Medium Hard Micro v2 – купить в Москве, цены в интернет-магазине «МногоСна».",
  "features": [
    "Арт. 3203-3421",
    "Рейтинг 5.0",
    "1 отзыв",
    "40 вопросов",
    "Купили 1 раз",
    "Конструкция: Пружинный блок S2000",
    "Количество пружин на спальное место: 2200 шт.",
    "Количество пружин на кв.м: 1100 шт.",
    "Жесткость верх: средняя",
    "Жесткость низ: средняя",
    "Макс. вес на одно спальное место: 170 кг",
    "Высота матраса: 21 см",
    "Гарантия: 7 лет",
    "Бренд: Luntek, серия Micro",
    "Состав слоев: съемный чехол, кокосовая койра, натуральный латекс, спанбонд, блок зональных независимых пружин, усиленный короб из ППУ с пружинами"
  ],
  "images": [
    {"url": "https://mnogosna.ru/upload/iblock/7df/pjilz02lex6too3xhrgtgxhz4b3fzl3h/r/2x/Matras-Luntek-Medium-Hard-Micro.webp", "isPhoto": true},
    {"url": "https://mnogosna.ru/upload/mpics/596/5rg2l117vvr46b779ia6dyf09q249jyi/r/2x/S2000-Blok-nezavisimykh-pruzhin-1100_min.webp", "isPhoto": true},
    {"url": "https://mnogosna.ru/upload/mpics/bb7/rhvztoqx7gezzqig9aa1w8k3rmy45ukp/r/2x/Kokosovaya-koyra-3-sm_min.webp", "isPhoto": true},   
    {"url": "https://mnogosna.ru/upload/mpics/157/ox5nkkc0aii2ocfdyxzt49ay6eved1u1/r/2x/Naturalnyy-lateks_1_min.webp", "isPhoto": true},     
    {"url": "https://mnogosna.ru/upload/mpics/6a2/dnl75pb760jebzsger41l7odcv80yhy7/r/2x/kokos-i-nat.-lateks_min.webp", "isPhoto": true},     
    {"url": "https://mnogosna.ru/upload/mpics/ba8/260xvqgsqgnvma2sn2ex388jz8v9mv9r/r/2x/korob03.webp", "isPhoto": true},
    {"url": "https://mnogosna.ru/upload/iblock/fa5/r/2x/isqgd3usvj897w80fy2torpbn0z7qxh5.webp", "isPhoto": true},
    {"url": "https://mnogosna.ru/upload/iblock/e36/fqdakpkuvtwboi5tgmu2g5y1mp2iy37p/r/2x/Matras-Luntek-Medium-Hard-Micro_2.webp", "isPhoto": true},
    {"url": "https://mnogosna.ru/upload/iblock/838/r/2x/deq1xb825jvhj6rzzv5vj22iqa4f0f9u.webp", "isPhoto": true},
    {"url": "https://mnogosna.ru/upload/iblock/b9b/cwpfnlgzcxbcn1ceo3q0lhxxn87sehns/r/2x/Matras-Luntek-Medium-Hard-Micro_2.webp", "isPhoto": true},
    {"url": "https://mnogosna.ru/upload/iblock/43b/uvrg9bor12y5dp5frejbkkeq7ea0qd4j/r/2x/Matras-Luntek-Medium-Hard-Micro_2.webp", "isPhoto": true},
    {"url": "https://mnogosna.ru/upload/mpics/6fd/mpeur1yzqhh6ropu42m5vp96v2k0ws8b/r/2x/matras-sredney-zhestkosti.webp", "isPhoto": true},   
    {"url": "https://mnogosna.ru/upload/mpics/7d3/pgotv4knbdg3z3mx1tx6uj121uigu1hb/r/2x/banner_consultaciya_min.webp", "isPhoto": false}     
  ]
}
```

### dvc repro
для `dvc repro` необходим `python < 3.13` для работы с `sentencepiece`

### inference
```cmd
python scripts/inference.py data/new_data.csv results/predictions.csv
```