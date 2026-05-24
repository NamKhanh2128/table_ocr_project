import json
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from dataset import TableOCRDataset
from model import TableSeq2Seq
from tqdm import tqdm
import os

def build_vocab(annotations_file):
    with open(annotations_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    vocab = {'<PAD>': 0, '<SOS>': 1, '<EOS>': 2, '<UNK>': 3}
    for item in data:
        for token in item['otsl_tokens']:
            if token not in vocab:
                vocab[token] = len(vocab)
    idx2token = {v: k for k, v in vocab.items()}
    return vocab, idx2token

def train():
    # ================== THAM SỐ ==================
    annotations_file = "../data/annotations.json"
    batch_size = 8
    img_size = 384
    max_len = 200
    d_model = 256
    hidden_dim = 512
    lr = 1e-4
    num_epochs = 50                # Huấn luyện 50 epoch từ đầu
    save_dir = "checkpoints"       # Thư mục lưu checkpoint
    # ===============================================

    os.makedirs(save_dir, exist_ok=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    token2idx, idx2token = build_vocab(annotations_file)
    vocab_size = len(token2idx)
    print(f"Vocab size: {vocab_size}")

    dataset = TableOCRDataset(annotations_file, token2idx, max_len, img_size, use_aug=True)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    model = TableSeq2Seq(vocab_size, d_model, hidden_dim).to(device)
    criterion = nn.CrossEntropyLoss(ignore_index=token2idx['<PAD>'])
    optimizer = optim.Adam(model.parameters(), lr=lr)

    print(f"Bắt đầu huấn luyện {num_epochs} epoch từ đầu...")
    for epoch in range(1, num_epochs + 1):
        model.train()
        total_loss = 0
        pbar = tqdm(dataloader, desc=f"Epoch {epoch}/{num_epochs}")
        for imgs, targets in pbar:
            imgs, targets = imgs.to(device), targets.to(device)
            outputs = model(imgs, targets, teacher_forcing_ratio=0.5)
            loss = criterion(outputs.reshape(-1, vocab_size), targets[:, 1:].reshape(-1))
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            pbar.set_postfix(loss=f"{loss.item():.4f}")

        avg_loss = total_loss / len(dataloader)
        print(f"Epoch {epoch}/{num_epochs} - avg loss: {avg_loss:.4f}")

        # Lưu checkpoint sau mỗi epoch
        checkpoint_path = os.path.join(save_dir, f"table_seq2seq_epoch{epoch}.pth")
        torch.save(model.state_dict(), checkpoint_path)
        print(f"💾 Đã lưu: {checkpoint_path}")

    print(f"✅ Huấn luyện hoàn tất! Checkpoint trong thư mục '{save_dir}'")

if __name__ == "__main__":
    train()