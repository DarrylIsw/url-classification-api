from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import pickle
from predict_url import predict_url

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class URLRequest(BaseModel):
    url: str

@app.get("/")
def home():
    return {
        "message": "Phishing Detection API Running"
    }

@app.post("/predict")
def predict(request: URLRequest):

    result = predict_url(request.url)

    return result