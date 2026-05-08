import pickle

with open("models/xgboost_url_classifier_opt.pkl", "rb") as f:
    model = pickle.load(f)

print("loaded")
