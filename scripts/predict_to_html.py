import sys, pickle, torch, os
from PIL import Image
from torchvision import transforms
from model import TableSeq2Seq

# ---------- Dự đoán ----------
def predict_image(image_path, model, token2idx, idx2token, device='cpu'):
    img_size = 384
    max_len = 200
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

# ---------- OTSL → HTML ----------
def otsl_to_html(tokens):
    if not tokens:
        return "<html><body>Không có dữ liệu</body></html>"
    if tokens[0] == '<SOS>':
        tokens = tokens[1:]

    html = "<html><head><meta charset='UTF-8'><style>table { border-collapse: collapse; } td, th { border: 1px solid black; padding: 4px 8px; }</style></head><body><table>"

    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t == '<table>':
            pass
        elif t == '</table>':
            html += "</table>"
        elif t == '<row>':
            html += "<tr>"
        elif t == '</row>':
            html += "</tr>"
        elif t == '<cell>':
            if i+1 < len(tokens):
                text = tokens[i+1]
                if text in ('</cell>', '<cell>', '<row>', '</row>', '</table>'):
                    html += "<td></td>"
                else:
                    if text == 'MERGED':
                        html += "<td style='background:#eee;'></td>"
                    else:
                        html += f"<td>{text}</td>"
                    i += 1
            if i+1 < len(tokens) and tokens[i+1] == '</cell>':
                i += 1
        i += 1

    html += "</body></html>"
    return html

# ---------- Chạy chính ----------
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Dùng: python predict_to_html.py <ảnh>")
        sys.exit(1)

    image_path = sys.argv[1]
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # Load vocab
    with open("../models/vocab.pkl", "rb") as f:
        vocab = pickle.load(f)
    token2idx = vocab["token2idx"]
    idx2token = vocab["idx2token"]

    # Load model với đúng cấu hình
    model = TableSeq2Seq(len(token2idx), d_model=256, hidden_dim=512).to(device)
    model.load_state_dict(torch.load("../models/best_model.pth", map_location=device))

    # Dự đoán
    pred_tokens = predict_image(image_path, model, token2idx, idx2token, device=device)
    print("Token dự đoán (30 token đầu):", ' '.join(pred_tokens[:30]), "..." if len(pred_tokens) > 30 else "")

    # Tạo HTML
    html_output = otsl_to_html(pred_tokens)
    out_file = "predicted_table.html"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html_output)
    print(f"✅ Đã lưu HTML dự đoán: {out_file}")

    # Copy ra Desktop Windows
    desktop = "/mnt/c/Users/KHANH/Desktop/predicted_table.html"
    os.system(f"cp {out_file} {desktop}")
    print(f"📂 Đã copy ra Desktop: {desktop}")