from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
import requests

app = FastAPI(title="Jina‑HTML‑Parser")

class URLRequest(BaseModel):
    url: HttpUrl

@app.post("/parse")
async def parse_url(req: URLRequest):
    jina_url = f"https://r.jina.ai/{req.url}"
    try:
        resp = requests.get(jina_url, timeout=30)
        resp.raise_for_status()
        # возвращаем Markdown напрямую
        return {"markdown": resp.text}
    except requests.HTTPError as e:
        raise HTTPException(status_code=400, detail=f"jina.ai returned HTTP {resp.status_code}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

