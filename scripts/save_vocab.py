import pickle
from train import build_vocab

token2idx, idx2token = build_vocab("../data/annotations.json")
with open("../models/vocab.pkl", "wb") as f:
    pickle.dump({"token2idx": token2idx, "idx2token": idx2token}, f)
print("Đã lưu vocab tại ../models/vocab.pkl")