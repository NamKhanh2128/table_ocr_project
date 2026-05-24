# 🚀 Quick Start Guide — Table OCR Project

## 📋 Project Status

- **Completion Rate:** 91% (20/22 components)
- **Status:** Production-ready with 2 optional scripts to finalize
- **Dataset:** 1000 training samples ready
- **Model:** Trained & saved (best_model.pth)
- **API:** FastAPI server ready to deploy

---

## ⚡ 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Check Model & Data Exist
```bash
# Verify model files
ls -la models/
# Output should show: best_model.pth, vocab.pkl

# Verify dataset
ls -la data/annotations.json
```

### 3. Run FastAPI Server
```bash
uvicorn app:app --port 8000 --reload
```

### 4. Test Endpoints
```bash
# Test health endpoint
curl http://localhost:8000/health

# Test parse-table endpoint
curl -X POST http://localhost:8000/parse-table \
     -F "file=@data/images_aug/0.png" | python -m json.tool
```

---

## 📚 All Available Scripts

### ✅ Core Scripts (Already Executed)

```bash
# Evaluate model performance
python scripts/evaluate.py
# Output: Token Accuracy: 95.64%, Exact Match: 74.00%
```

### ⏳ Optional Scripts (Ready to Run)

```bash
# 1. Error Analysis (analyze 200 test samples)
python scripts/analyze_errors.py
# Output: error_report.txt with detailed error breakdown

# 2. Demo Prediction (5 sample images)
python scripts/demo_predict.py
# Output: outputs/*_pred.html + outputs/*_gt.html

# 3. Export ONNX Models
python scripts/export_onnx.py
# Output: models/encoder.onnx + models/decoder_step.onnx

# 4. ONNX Inference + Benchmark
python scripts/predict_onnx.py --benchmark
# Output: Performance comparison vs PyTorch

# 5. Add Complex Samples (100 more training samples)
python scripts/add_complex_samples.py
# Output: annotations.json updated to 1100 samples
```

---

## 🎯 Recommended Usage

### For Evaluation
```bash
# Get detailed error analysis
python scripts/analyze_errors.py
cat error_report.txt
```

### For Demo
```bash
# Generate prediction examples
python scripts/demo_predict.py

# Open outputs/0_pred.html in browser to see predictions
# Compare with outputs/0_gt.html for ground truth
```

### For Production
```bash
# Run FastAPI server
uvicorn app:app --host 0.0.0.0 --port 8000

# Or use Docker
docker build -t table-parser .
docker run -p 8000:8000 table-parser
```

### For Optimization
```bash
# Export to ONNX for faster inference
python scripts/export_onnx.py

# Test ONNX performance
python scripts/predict_onnx.py --benchmark
```

---

## 📊 Dataset Information

### Current Dataset
- **Total Samples:** 1000
- **Training Set:** 1000 (all used for training)
- **Test Set:** 200 (last 200 of training set, used for evaluation)
- **Templates:** 8 administrative table templates
- **Augmentation:** 10 different transforms per image

### Available in Data Folder
```
data/
  ├── annotations.json      # 1000 entries with metadata
  ├── images/               # 1000 rendered PNG images
  ├── images_aug/           # 1000 augmented PNG images
  └── labels/               # 1000 HTML ground truth labels
```

### Expand Dataset (Optional)
To add 100 complex samples (2-3 level headers with rowspan/colspan):
```bash
python scripts/add_complex_samples.py
# Results: annotations.json will have 1100 samples
```

---

## 🔌 API Usage

### Health Check
```bash
curl http://localhost:8000/health

# Response:
# {
#   "status": "ok",
#   "vocab_size": 1234,
#   "device": "cpu"
# }
```

### Parse Table
```bash
curl -X POST http://localhost:8000/parse-table \
     -F "file=@my_table.png" | python -m json.tool

# Response:
# {
#   "html": "<html><table>...",
#   "tokens": ["<SOS>", "<table>", "<row>", "<cell>", ...]
# }
```

### Python Client Example
```python
import requests
import json

# Upload image
with open('my_table.png', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/parse-table',
        files={'file': f}
    )

# Parse response
result = response.json()
html = result['html']
tokens = result['tokens']

# Save HTML
with open('output.html', 'w') as f:
    f.write(html)
```

---

## 🐳 Docker Usage

### Build Image
```bash
docker build -t table-parser .
```

### Run Container
```bash
# Run in foreground
docker run -p 8000:8000 table-parser

# Run in background
docker run -d -p 8000:8000 --name table-parser table-parser

# View logs
docker logs table-parser

# Stop container
docker stop table-parser
```

### Test Container
```bash
# Check if running
curl http://localhost:8000/health

# Send request
curl -X POST http://localhost:8000/parse-table \
     -F "file=@data/images_aug/0.png"
```

---

## 📈 Model Information

### Architecture
- **Encoder:** ResNet18 (pretrained ImageNet)
  - Input: 384×384 RGB image
  - Output: 144 spatial tokens (12×12), 256 dim each
  
- **Decoder:** LSTM with Bahdanau Attention
  - Embedding dim: 256
  - Hidden dim: 512
  - Max output length: 200 tokens
  
- **Attention:** Bahdanau-style (uses query + key attention)

### Performance
- **Token Accuracy:** 95.64% (correct tokens at each position)
- **Exact Match Rate:** 74.00% (entire sequence matches)
- **Evaluation Set:** 200 test samples (last 200 of training data)

### Model Files
```
models/
  ├── best_model.pth    # ~45MB, complete model weights
  ├── vocab.pkl         # Token dictionary (token2idx, idx2token)
  ├── encoder.onnx      # (optional) ONNX encoder
  └── decoder_step.onnx # (optional) ONNX decoder step
```

---

## 🛠️ Troubleshooting

### Import Errors
If you get import errors, make sure:
1. Dependencies installed: `pip install -r requirements.txt`
2. Python version ≥ 3.8
3. torch and torchvision installed correctly

### Model Loading Errors
```bash
# Check model file exists
ls -la models/best_model.pth

# Check vocab file exists
ls -la models/vocab.pkl

# Verify paths in scripts (they should auto-find)
```

### CUDA Not Available
- This project runs on CPU by default
- Set `device='cpu'` in scripts (already set)
- To use GPU (if available): modify scripts to use `torch.cuda.is_available()`

### File Path Issues
- All scripts handle relative paths automatically
- Can run from project root: `python scripts/script_name.py`
- Can run from scripts dir: `cd scripts && python script_name.py`

---

## 📋 Complete Workflow

### Phase 1: Evaluate
```bash
python scripts/evaluate.py
# Verify model: Token Acc 95.64%, EM 74.00%
```

### Phase 2: Analyze
```bash
python scripts/analyze_errors.py
# Get error breakdown: error_report.txt
```

### Phase 3: Demo
```bash
python scripts/demo_predict.py
# Generate sample predictions: outputs/*.html
```

### Phase 4: Deploy
```bash
# Option A: FastAPI
uvicorn app:app --port 8000

# Option B: Docker
docker build -t table-parser . && docker run -p 8000:8000 table-parser
```

### Phase 5: Optimize (Optional)
```bash
python scripts/export_onnx.py
python scripts/predict_onnx.py --benchmark
```

### Phase 6: Expand (Optional)
```bash
python scripts/add_complex_samples.py
# Dataset now has 1100 samples
```

---

## 📊 Report Files

Three comprehensive reports have been generated:

1. **REPORT.html** — Complete project report with all details
2. **COMPLETION_SUMMARY.md** — Quick markdown summary
3. **COMPARISON_REPORT.html** — Detailed Baocao.md vs Reality comparison

Open any HTML file in your browser for visual reports.

---

## 🎯 Next Steps

### To Achieve 100% Completion
1. Run `python scripts/analyze_errors.py`
2. Run `python scripts/demo_predict.py`
3. Run `python scripts/export_onnx.py`
4. (Optional) Run `python scripts/add_complex_samples.py`

### To Deploy Production
1. Verify FastAPI runs: `uvicorn app:app --port 8000`
2. Build Docker image: `docker build -t table-parser .`
3. Run container: `docker run -p 8000:8000 table-parser`
4. Test health: `curl http://localhost:8000/health`

### To Further Improve
- Implement beam search for better exact match rate
- Add real-world test data (actual scanned documents)
- Integrate text OCR for cell content extraction
- Add GPU support for faster inference
- Set up monitoring and logging

---

## 📞 Support

- **Configuration:** Check scripts for hyperparameters
- **Paths:** All scripts auto-detect project root
- **Dependencies:** `pip install -r requirements.txt`
- **Errors:** Check error_report.txt after running analyze_errors.py

---

*Quick Start Guide for Table OCR Project*  
*Last Updated: 24/05/2026*
