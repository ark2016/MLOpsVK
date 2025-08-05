#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Smoke-тесты стека
  parser (7000) → gateway (7100) → llama / mistral
                ↘ classifier (7200)
"""

import json
import os
import sys
import textwrap
from typing import List

import requests
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

# --------------------------------------------------------------------------- #
#  Конфиг

HOST = os.getenv("STACK_HOST", "localhost")
PORTS = {"parser": 7000, "gateway": 7100, "classifier": 7200}

URLS_TO_TEST: List[str] = [
    "https://www.bosco.ru/catalog/men/odezhda/palto-i-kurtki/palto/",
    "https://www.yar.bestmebelshop.ru/catalog/shkafy-radiusnye/shkaf-radiusnyy-sonet-2-bms/",
    "https://mnogosna.ru/tipy-matrasov/proizvoditeli/luntek/micro-lk/matras-luntek-medium-hard-micro/",
]

console = Console()

# --------------------------------------------------------------------------- #
#  Утилиты

def endpoint_url(svc: str, path: str) -> str:
    return f"http://{HOST}:{PORTS[svc]}{path}"

def check_status(resp: requests.Response, expected: int = 200) -> None:
    if resp.status_code != expected:
        console.print(f"[red]❌  {resp.url} → {resp.status_code}[/]")
        console.print(resp.text)
        sys.exit(1)

# --------------------------------------------------------------------------- #
#  Smoke-тесты

def test_gateway_ping() -> None:
    resp = requests.post(
        endpoint_url("gateway", "/chat"),
        json={"messages": [{"role": "user", "content": "ping"}]},
        timeout=120,
    )
    check_status(resp)
    data = resp.json()
    assert "choices" in data, "gateway schema"

def test_parser_single(url: str) -> str:
    resp = requests.post(
        endpoint_url("parser", "/parse"),
        json={"url": url},
        timeout=30,
    )
    check_status(resp)
    data = resp.json()
    assert isinstance(data.get("text"), str)
    return data["text"]

def test_classifier(text: str, top_k: int = 3):
    resp = requests.post(
        endpoint_url("classifier", "/predict"),
        json={"text": text, "top_k": top_k},
        timeout=120,
    )
    check_status(resp)
    data = resp.json()
    assert "predictions" in data and "scores" in data
    return data

# --------------------------------------------------------------------------- #
#  Entry-point

def run() -> None:
    console.print(Panel("[bold cyan]MLOps Stack smoke-tests[/]"))

    # 1. Gateway ping
    console.print("[bold]1. Ping gateway[/]")
    test_gateway_ping()
    console.print("[green]✓ gateway OK[/]\n")

    # 2. Parse → Classify
    table = Table(title="Parse → Classify")
    table.add_column("URL", style="cyan", overflow="fold")
    table.add_column("Category (top-1)", style="magenta")
    table.add_column("Score", style="yellow")

    for url in URLS_TO_TEST:
        text = test_parser_single(url)
        result = test_classifier(text, top_k=1)
        table.add_row(url, result["predictions"][0], f"{result['scores'][0]:.3f}")

    console.print(table)
    console.print("[bold green]Все smoke-тесты прошли успешно![/]")

if __name__ == "__main__":
    run()

