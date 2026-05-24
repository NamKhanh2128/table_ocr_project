import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models

class EncoderCNN(nn.Module):
    def __init__(self, d_model=256):
        super().__init__()
        resnet = models.resnet18(pretrained=True)
        modules = list(resnet.children())[:-2]
        self.cnn = nn.Sequential(*modules)
        self.fc = nn.Linear(512, d_model)
        self.relu = nn.ReLU()

    def forward(self, images):
        features = self.cnn(images)  # (B,512,H,W)
        B, C, H, W = features.shape
        features = features.permute(0,2,3,1).reshape(B, H*W, C)
        features = self.fc(features)
        return self.relu(features)

class Attention(nn.Module):
    def __init__(self, d_model, attn_dim, hidden_dim):
        super().__init__()
        self.hidden_proj = nn.Linear(hidden_dim, d_model)
        self.Wa = nn.Linear(d_model, attn_dim)
        self.Ua = nn.Linear(d_model, attn_dim)
        self.Va = nn.Linear(attn_dim, 1)

    def forward(self, encoder_outputs, decoder_hidden):
        decoder_hidden = self.hidden_proj(decoder_hidden)  # (B, d_model)
        decoder_hidden = decoder_hidden.unsqueeze(1)       # (B, 1, d_model)
        attn = torch.tanh(self.Wa(encoder_outputs) + self.Ua(decoder_hidden))
        scores = self.Va(attn).squeeze(-1)
        attn_weights = F.softmax(scores, dim=1)
        context = torch.bmm(attn_weights.unsqueeze(1), encoder_outputs).squeeze(1)
        return context, attn_weights

class DecoderLSTM(nn.Module):
    def __init__(self, vocab_size, d_model=256, hidden_dim=512):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, d_model)
        self.lstm_cell = nn.LSTMCell(d_model + d_model, hidden_dim)
        self.attention = Attention(d_model, attn_dim=256, hidden_dim=hidden_dim)
        self.fc = nn.Linear(hidden_dim, vocab_size)
        self.hidden_dim = hidden_dim

    def forward_step(self, token, encoder_outputs, h, c):
        emb = self.embedding(token)
        context, _ = self.attention(encoder_outputs, h)
        lstm_input = torch.cat([emb, context], dim=1)
        h_next, c_next = self.lstm_cell(lstm_input, (h, c))
        output = self.fc(h_next)
        return output, h_next, c_next

class TableSeq2Seq(nn.Module):
    def __init__(self, vocab_size, d_model=256, hidden_dim=512):
        super().__init__()
        self.encoder = EncoderCNN(d_model)
        self.decoder = DecoderLSTM(vocab_size, d_model, hidden_dim)
        self.hidden_dim = hidden_dim

    def forward(self, images, target_tokens, teacher_forcing_ratio=0.5):
        B, max_len = target_tokens.shape
        device = images.device
        encoder_outputs = self.encoder(images)
        h = torch.zeros(B, self.hidden_dim).to(device)
        c = torch.zeros(B, self.hidden_dim).to(device)
        input_token = target_tokens[:,0]
        outputs = []
        for t in range(1, max_len):
            output, h, c = self.decoder.forward_step(input_token, encoder_outputs, h, c)
            outputs.append(output.unsqueeze(1))
            teacher_force = torch.rand(1).item() < teacher_forcing_ratio
            top1 = output.argmax(1)
            input_token = target_tokens[:,t] if teacher_force else top1
        return torch.cat(outputs, dim=1)
