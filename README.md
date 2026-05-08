# Phishing Detection API

FastAPI + XGBoost phishing URL detection API.

## Endpoint

POST /predict

Example request:

```json
{
  "url": "https://paypal-secure-login.ru"
}