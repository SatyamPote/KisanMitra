# 🌾 KisanMitra: a multilingual farm advisor built with Adaption

India has more than 140 million farm holdings, most of them small. When a crop gets sick or a scheme payment
doesn't arrive, farmers need clear, safe advice **in their own language**, right away.
General-purpose LLMs give long, generic answers, often only in English, and rarely mention safe pesticide use.

**KisanMitra** is a small (1.5B-parameter) model that answers farm questions in **English, Hindi and Kannada**
with short, practical, safety-aware steps. It is small enough to run on cheap hardware.

## How it was built

```
50 hand-written expert seed Q&As (EN / HI / KN)
          │
          ▼
Adaption Adaptive Data
  • Blueprint: rules (short steps, safety line, same language, no brand names)
  • Expand: grow seeds into a large, diverse dataset
  • Optimize: raise data quality
  • Translate: cover Hindi and Kannada
          │
          ▼
LoRA fine-tune of Qwen2.5-1.5B-Instruct on a free Kaggle T4 GPU
          │
          ▼
Evaluate (held-out seeds): base vs. KisanMitra: chrF + safety-mention rate
          │
          ▼
Hugging Face model + free Gradio Space demo
```

## Repo layout

| Path | What |
|---|---|
| `scripts/build_seed.py` | Hand-written seed dataset → `data/seed_*.jsonl`, `data/seed_all.csv` |
| `scripts/make_notebook.py` | Generates the Kaggle training notebook |
| `notebooks/kisanmitra_finetune.ipynb` | Fine-tune + evaluate + push to HF (free T4) |
| `space/` | Gradio demo for a free Hugging Face Space |

## Results

| Metric (held-out questions) | Base Qwen2.5-1.5B | KisanMitra |
|---|---|---|
| chrF vs. expert answers | _fill in_ | _fill in_ |
| Safety / referral mention rate | _fill in_ | _fill in_ |

## Links
- Hugging Face: https://huggingface.co/satu1234/KisanMitra
- Kaggle: https://www.kaggle.com/satyampote
- LinkedIn: https://www.linkedin.com/feed/update/urn:li:share:7539942645985443841/
- HackCulture submission: Adaptive Intelligence Challenge by Adaption x HackCulture
## Disclaimer
KisanMitra gives general guidance only. Always follow pesticide label doses and confirm with your local
Krishi Vigyan Kendra (KVK) or the Kisan Call Centre (1800-180-1551).
