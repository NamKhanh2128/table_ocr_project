import json, torch
from torch.utils.data import Dataset
from PIL import Image
from torchvision import transforms

class TableOCRDataset(Dataset):
    def __init__(self, annotations_file, token2idx, max_len=200, img_size=384, use_aug=False):
        with open(annotations_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        self.token2idx = token2idx
        self.max_len = max_len
        self.use_aug = use_aug
        self.transform = transforms.Compose([
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485,0.456,0.406], std=[0.229,0.224,0.225])
        ])

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        item = self.data[idx]
        img_path = item['image_aug'] if self.use_aug else item['image_clean']
        image = Image.open(img_path).convert("RGB")
        image = self.transform(image)

        tokens = item['otsl_tokens']
        token_ids = [self.token2idx['<SOS>']]
        for t in tokens[1:]:
            token_ids.append(self.token2idx.get(t, self.token2idx['<UNK>']))
        token_ids = token_ids[:self.max_len]
        token_ids += [self.token2idx['<PAD>']] * (self.max_len - len(token_ids))
        return image, torch.tensor(token_ids, dtype=torch.long)

