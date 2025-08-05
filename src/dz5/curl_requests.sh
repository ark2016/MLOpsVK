#!/bin/bash
# Сервис модели: health
curl -i http://localhost:8001/health
curl http://localhost:8001/health
curl -w "\nStatus: %{http_code}\n" http://localhost:8001/health

# Сервис модели: predict
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"items":[{"text":"Матрас Luntek Medium Hard Micro v2 – купить в Москве, цены в интернет-магазине «МногоСна»."}]}'

curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"items":[{"text":"Сверло по металлу Makita HSS-G 13x295мм (P-63688) предназначено для легированной и нелегированной стали. Угол заточки 118°."}]}'

curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"items":[{"text":"ПОЛИСФЕРА Слайдер дизайн для ногтей Неоновый Яркий микс 004 — яркие неоновые слайды для модного маникюра."}]}'

# Бизнес‑сервис: predict_by_url
curl -X POST http://localhost:8000/predict_by_url \
  -H "Content-Type: application/json" \
  -d '{"url":"https://mnogosna.ru/tipy-matrasov/proizvoditeli/luntek/micro-lk/matras-luntek-medium-hard-micro/140x180/"}'

curl -X POST http://localhost:8000/predict_by_url \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.tmktools.ru/product/sverlo-po-metallu-udlinennoe-makita-hss-g-13x205x295/"}'

curl -X POST http://localhost:8000/predict_by_url \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.letu.ru/product/polisfera-slaider-dizain-dlya-nogtei-neonovyi-yarkii-miks-004/123300470"}'

# Бизнес‑сервис: predict_by_text_image
curl -X POST http://localhost:8000/predict_by_text_image \
  -H "Content-Type: application/json" \
  -d '{"product_text":"Сверло по металлу Makita HSS-G 13x295мм (P-63688)","image_urls":["https://www.tmktools.ru/thumbnail/fc/a3/7c/fca37cba912d637c1385e9e6c4c03a6b8612a931_1200_1200.jpg","https://www.tmktools.ru/thumbnail/fc/a3/7c/fca37cba912d637c1385e9e6c4c03a6b8612a931_140_140.jpg","https://www.tmktools.ru/thumbnail/fc/a3/7c/fca37cba912d637c1385e9e6c4c03a6b8612a931_70_70.jpg"]}'

curl -X POST http://localhost:8000/predict_by_text_image \
  -H "Content-Type: application/json" \
  -d '{"product_text":"Матрас Luntek Medium Hard Micro v2","image_urls":["https://mnogosna.ru/upload/iblock/7df/pjilz02lex6too3xhrgtgxhz4b3fzl3h/r/2x/Matras-Luntek-Medium-Hard-Micro.webp","https://mnogosna.ru/upload/mpics/596/5rg2l117vvr46b779ia6dyf09q249jyi/r/2x/S2000-Blok-nezavisimykh-pruzhin-1100_min.webp","https://mnogosna.ru/upload/mpics/bb7/rhvztoqx7gezzqig9aa1w8k3rmy45ukp/r/2x/Kokosovaya-koyra-3-sm_min.webp"]}'

curl -X POST http://localhost:8000/predict_by_text_image \
  -H "Content-Type: application/json" \
  -d '{"product_text":"ПОЛИСФЕРА Слайдер дизайн для ногтей Неоновый Яркий микс 004","image_urls":["https://www.letu.ru/common/img/pim/2025/01/AUX_01c7a0a6-8273-4aab-8a14-403105539cf9.jpg","https://www.letu.ru/common/img/pim/2025/01/AUX_a4b1d3df-b7f1-468d-84e7-7297b9eaf444.jpg","https://www.letu.ru/common/img/pim/2025/01/AUX_7e614c1a-583f-4965-a3a1-400a59fe90e6.jpg"]}'
