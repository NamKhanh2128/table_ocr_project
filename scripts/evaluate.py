import json
import torch
from torch.utils.data import DataLoader, Subset
from dataset import TableOCRDataset
from model import TableSeq2Seq
from train import build_vocab

def evaluate(annotations_file, model_path):
    # ========== CẤU HÌNH NÀY PHẢI KHỚP VỚI CHECKPOINT ==========
    max_len = 200
    img_size = 384      # checkpoint được train với ảnh 384x384
    d_model = 256       # checkpoint có d_model=256
    hidden_dim = 512    # checkpoint có hidden_dim=512

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    token2idx, idx2token = build_vocab(annotations_file)
    vocab_size = len(token2idx)

    # Dataset dùng ảnh sạch, img_size=384
    full_dataset = TableOCRDataset(annotations_file, token2idx, max_len, img_size, use_aug=False)
    test_size = min(200, len(full_dataset))
    test_indices = range(len(full_dataset) - test_size, len(full_dataset))
    test_set = Subset(full_dataset, test_indices)
    test_loader = DataLoader(test_set, batch_size=8, shuffle=False)

    # Khởi tạo model với đúng kích thước
    model = TableSeq2Seq(vocab_size, d_model=d_model, hidden_dim=hidden_dim).to(device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()

    total_tokens = correct_tokens = exact_matches = 0
    with torch.no_grad():
        for imgs, targets in test_loader:
            imgs = imgs.to(device)
            outputs = model(imgs, targets, teacher_forcing_ratio=0.0)
            predictions = outputs.argmax(-1)        # (B, seq_len)
            ground_truth = targets[:, 1:]           # bỏ <SOS>

            for pred, gt in zip(predictions, ground_truth):
                mask = gt != token2idx['<PAD>']
                pred_tokens = pred[mask]
                gt_tokens = gt[mask]
                if torch.equal(pred_tokens, gt_tokens):
                    exact_matches += 1
                total_tokens += len(gt_tokens)
                correct_tokens += (pred_tokens == gt_tokens).sum().item()

    token_accuracy = correct_tokens / total_tokens if total_tokens > 0 else 0
    exact_match_rate = exact_matches / len(test_set)

    print(f"Kết quả trên tập test ({len(test_set)} mẫu):")
    print(f"Token Accuracy: {token_accuracy:.4f} ({token_accuracy*100:.2f}%)")
    print(f"Exact Match Rate: {exact_match_rate:.4f} ({exact_match_rate*100:.2f}%)")
    return token_accuracy, exact_match_rate

if __name__ == "__main__":
    evaluate("../data/annotations.json", "../models/best_model.pth")