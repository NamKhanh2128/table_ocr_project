import json
import torch
from PIL import Image
from torchvision import transforms
from model import TableSeq2Seq
from train import build_vocab
import random
import os
import glob

def predict_image(image_path, model, token2idx, idx2token, max_len=128, img_size=384, device='cpu'):
    """
    Dự đoán chuỗi OTSL từ ảnh bảng.
    Tham số đầu tiên là image_path (string), thứ hai là model.
    """
    transform = transforms.Compose([
        transforms.Resize((img_size, img_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225])
    ])
    img = Image.open(image_path).convert("RGB")
    img = transform(img).unsqueeze(0).to(device)

    model.eval()
    with torch.no_grad():
        encoder_outputs = model.encoder(img)
        B = encoder_outputs.size(0)
        h = torch.zeros(B, model.hidden_dim).to(device)
        c = torch.zeros(B, model.hidden_dim).to(device)
        token = torch.tensor([token2idx['<SOS>']]).to(device)
        pred_tokens = []

        for _ in range(max_len):
            output, h, c = model.decoder.forward_step(token, encoder_outputs, h, c)
            token = output.argmax(1)
            token_id = token.item()
            if token_id == token2idx['<EOS>']:
                break
            pred_tokens.append(idx2token.get(token_id, '<UNK>'))
    return pred_tokens


def find_latest_checkpoint(directory="."):
    """Tự động tìm file .pth có số epoch lớn nhất."""
    pattern = os.path.join(directory, "table_seq2seq_epoch*.pth")
    files = glob.glob(pattern)
    if not files:
        return None
    # Sắp xếp theo số epoch giảm dần
    latest = sorted(files, key=lambda x: int(x.split("_epoch")[-1].split(".pth")[0]), reverse=True)[0]
    return latest


if __name__ == "__main__":
    annotations_file = "../data/annotations.json"
    token2idx, idx2token = build_vocab(annotations_file)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # Tự động tìm checkpoint mới nhất
    checkpoint = find_latest_checkpoint()
    if checkpoint is None:
        print("❌ Không tìm thấy file checkpoint nào (table_seq2seq_epoch*.pth).")
        exit(1)
    print(f"✅ Sử dụng checkpoint: {checkpoint}")

    model = TableSeq2Seq(len(token2idx))
    model.load_state_dict(torch.load(checkpoint, map_location=device))
    model.to(device)

    with open(annotations_file, encoding="utf-8") as f:
        data = json.load(f)

    # Lấy 5 mẫu ngẫu nhiên để kiểm tra
    test_samples = random.sample(data, 5)

    for sample in test_samples:
        img_path = sample['image_clean']
        print(f"\n📷 Ảnh: {img_path}")
        print(f"🏷️  Nhãn gốc (20 token đầu): {' '.join(sample['otsl_tokens'][:20])}...")

        pred = predict_image(img_path, model, token2idx, idx2token, device=device)
        print(f"🤖 Dự đoán: {' '.join(pred)}")
        print("-" * 50)