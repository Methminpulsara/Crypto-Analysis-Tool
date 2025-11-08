# pip install fastapi
# pip install uvicorn
# pip install python-dotenv
# pip install requests
import json
import os
from typing import List
from dotenv import load_dotenv
import requests
from fastapi import FastAPI
from model import CryptoAnalysisRequest


load_dotenv()

OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")
OPENROUTER_URL = os.getenv("OPENROUTER_URL")
COINGEKO_URL = os.getenv("COINGEKO_URL")

app = FastAPI(title="Crypto analysis AI Tool")


def get_crypto_insights(coin_list: List[str]):
    params = {
        "ids": ",".join(coin_list),
        "vs_currency": "usd"
    }

    resp = requests.get(COINGEKO_URL, params=params)

    return resp.json()


SYSTEM_PROMPT = """
You are a "CryptoAnalyst AI" - a professional crypto market analyst.

You will be given recent market for data for several crypto currencies (price, market cap, volume, 24h change)

Your job is to give a comprehensive analysis on the provided crypto data
"""


def call_openrouter_api(market_data):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": "meta-llama/llama-3.3-70b-instruct:free",
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT

            },
            {
                "role": "user",
                "content": f"Here is the market data - {json.dumps(market_data , indent=2)}"
            }
        ]
    }
    llm_response = requests.post(OPENROUTER_URL , json=body , headers=headers)
    print(llm_response)
    return llm_response.json()['choices'][0]['message']['content']


@app.post("/crypto/analyze")
def crypto_analyze(request: CryptoAnalysisRequest):
    crypto_data = get_crypto_insights(request.coins)
    print(crypto_data)
    print(crypto_data[0]["id"])
    market_data = [{
        "name": data["name"],
        "symbol": data["symbol"],
        "current_price": data["current_price"],
        "market_cap": data["market_cap"],
        "total_volume": data["total_volume"],
        "price_change_percentage_24h": data["price_change_percentage_24h"]
    } for data in crypto_data]

    return  call_openrouter_api(market_data)

#
# if __name__ == "main":
#     get_crypto_insights(["bitcoin "])
