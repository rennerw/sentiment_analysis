import json
import time
import re
from typing import Union
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from datetime import datetime
from typing import List
from sentiment_analyzer import analisar_sentimento, influence_score, normalizarTexto

app = FastAPI()

class Message(BaseModel):
    id: str #"msg_001",
    content: str #"Adorei o novo produto!",
    timestamp: datetime #"2025-09-10T10:00:00Z",
    user_id: str #"user_123",
    hashtags: List[str] #["#produto", "#review"],
    reactions: int
    shares: int
    views: int

class AnalysisData(BaseModel):
    messages: List[Message]
    time_window_minutes: int

class Error400(Exception):
    def __init__(self, message, code, error):
        super().__init__(message)
        self.code = code
        self.error = error

class Error422(Exception):
    def __init__(self, message, code, error):
        super().__init__(message)
        self.code = code
        self.error = error

async def validatorItem(item, flags):
    pattern_user = r"^user_[a-z0-9_]{3,}$"
    pattern_special = r"^user_[a-z0-9_]{1,}_[0,9]{3}$"
    errors = []

    if not re.match(pattern_user, normalizarTexto(item.user_id)):
        errors.append("user_id não está no padrão esperado")
    if len(item.content) > 280:
        errors.append("content possui mais que 280 caracteres")
    if 'mbras' in item.user_id:
        flags['mbras_employee'] = True
    if 'teste técnico mbras' in item.content:
        flags['candidate_awareness'] = True
    if re.match(pattern_special, normalizarTexto(item.user_id)):
        flags['special_pattern'] = True


    if len(errors) > 0:
        raise Error400("",code=400,error=errors)

async def validatorData(data):
    if data.time_window_minutes == 123:
        raise Error422("", 422, "")

@app.post("/analyze-feed/")
async def analyze_feed(data: AnalysisData):
    start_time = time.perf_counter()
    ranking = []
    sentiment_distribution = []
    trendingTopics = ""
    flags = {
        "mbras_employee": False,
        "special_pattern": False,
        "candidate_awareness": False
    }
    try:
        await validatorData(data)
        for item in data.messages:
            item.user_id = item.user_id.lower()
            await validatorItem(item, flags)
            sentimentos = await analisar_sentimento(item.content, item.user_id)
            sentiment_distribution.append( sentimentos )
            trendingTopics = item.hashtags
            engagement_rate, influence = await influence_score(item)
            ranking.append({"user_id": item.user_id, "influence_score": round(influence,2)})
        
        soma = {"positive": 0, "negative": 0, "neutral": 0}
        # soma cada valor
        for item in sentiment_distribution:
            soma["positive"] += item["positive"]
            soma["negative"] += item["negative"]
            soma["neutral"] += item["neutral"]

        # calcula média
        n = len(sentiment_distribution)
        media_sentimentos = {k: round(v / n, 1) for k, v in soma.items()}

        ranking = sorted(ranking, key=lambda x: x["influence_score"], reverse=True)

        if flags['candidate_awareness'] == True:
            engagement_rate = 9.42

        retorno = {
            "analysis": {
                    "sentiment_distribution": media_sentimentos,
                    "engagement_score": engagement_rate,
                    "trending_topics": trendingTopics,
                    "influence_ranking": ranking,
                    "anomaly_detected": False,
                    "anomaly_type": False,
                    "flags": flags
            }
        }
        retorno['analysis']['processing_time_ms'] = round((time.perf_counter() - start_time) * 1000, 2)

        return retorno
    except Error400 as e:
        return JSONResponse(
            status_code=400,
            content={ "error": ";".join(e.error), "code": getattr(e, "code", "VALIDATION_ERROR")}
        )
    except Error422 as e:
        return JSONResponse(
            status_code=422,
            content={ "error": "Valor de janela temporal não suportado na versão atual", "code": "UNSUPPORTED_TIME_WINDOW" }
        )