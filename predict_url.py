import joblib
import pandas as pd

from feature_extractor import extract_features

# =========================================================
# LOAD FILES
# =========================================================

model = joblib.load(
    "models/xgboost_url_classifier_opt.pkl"
)

feature_columns = joblib.load(
    "models/feature_columns_opt.pkl"
)

scheme_encoder = joblib.load(
    "models/scheme_encoder.pkl"
)

tld_encoder = joblib.load(
    "models/tld_encoder.pkl"
)

label_mapping = joblib.load(
    "models/label_mapping.pkl"
)

# =========================================================
# PREDICTION FUNCTION
# =========================================================

def predict_url(url):

    # ------------------------
    # Extract raw features
    # ------------------------

    features = extract_features(url)

    # ------------------------
    # Encode categorical features
    # ------------------------

    try:
        features["scheme_encoded"] = (
            scheme_encoder.transform(
                [features["scheme"]]
            )[0]
        )
    except:
        features["scheme_encoded"] = -1

    try:
        features["tld_encoded"] = (
            tld_encoder.transform(
                [features["tld"]]
            )[0]
        )
    except:
        features["tld_encoded"] = -1

    # ------------------------
    # Remove raw categorical columns
    # ------------------------

    if "scheme" in features:
        del features["scheme"]

    if "tld" in features:
        del features["tld"]

    # ------------------------
    # Create dataframe
    # ------------------------

    df = pd.DataFrame([features])

    # ------------------------
    # Match training feature order
    # ------------------------

    df = df.reindex(
        columns=feature_columns,
        fill_value=0
    )

    # ------------------------
    # Predict
    # ------------------------

    prediction = model.predict(df)[0]

    # ------------------------
    # Prediction probability
    # ------------------------

    probability = model.predict_proba(df)[0].max()

    # ------------------------
    # Decode label
    # ------------------------

    label = label_mapping[prediction]

    return {
        "prediction": label,
        "confidence": float(probability)
    }