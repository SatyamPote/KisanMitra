"""Generate notebooks/kisanmitra_finetune.ipynb (runs on a free Kaggle T4 GPU)."""
import json
from pathlib import Path

CELLS = [
    ("md", """# KisanMitra: fine-tuning a multilingual farm advisor on Adaption-optimized data

**Pipeline:** hand-written seed Q&A (EN/HI/KN) → **Adaption Adaptive Data** (expand, quality-optimize, translate) → LoRA fine-tune of `Qwen2.5-1.5B-Instruct` on a free Kaggle T4 → evaluate base vs. fine-tuned → push to Hugging Face.

Before running:
1. *Add Input* → attach the Kaggle dataset that holds the Adaption export (CSV or JSONL) **and** `seed_test.jsonl`.
2. *Add-ons → Secrets* → add `HF_TOKEN` (a Hugging Face **write** token).
3. *Settings → Accelerator* → **GPU T4 x2**. *Internet* → **On**."""),
    ("code", """!pip -q install -U "transformers>=4.45" "peft>=0.13" "accelerate>=1.0" datasets sacrebleu huggingface_hub"""),
    ("code", """import glob, json, os, random
import pandas as pd, torch
from datasets import Dataset

BASE_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
HF_USER    = "YOUR_HF_USERNAME"          # <-- change me
HF_REPO    = f"{HF_USER}/KisanMitra-1.5B"
SYSTEM = ("You are KisanMitra, a friendly farm advisor for small and marginal farmers in India. "
          "Answer in the same language as the question, in short, practical steps. "
          "For pesticides, always tell the farmer to follow the label dose and wear protection. "
          "When unsure, suggest the nearest Krishi Vigyan Kendra (KVK) or the Kisan Call Centre (1800-180-1551).")

# Adaption exports may name columns differently; map the common ones.
Q_COLS = ["instruction", "prompt", "question", "input", "query"]
A_COLS = ["response", "completion", "answer", "output", "enhanced_completion", "chosen"]

def load_any(path):
    df = pd.read_json(path, lines=True) if path.endswith(".jsonl") else pd.read_csv(path)
    q = next(c for c in Q_COLS if c in df.columns)
    a = next(c for c in A_COLS if c in df.columns)
    return df.rename(columns={q: "instruction", a: "response"})[["instruction", "response"]]

files = [f for f in glob.glob("/kaggle/input/**/*", recursive=True)
         if f.endswith((".csv", ".jsonl")) and "seed_test" not in f and "seed_all" not in f]
print("training files:", files)
train_df = pd.concat([load_any(f) for f in files]).dropna().drop_duplicates("instruction")
test_df  = load_any(glob.glob("/kaggle/input/**/seed_test.jsonl", recursive=True)[0])
train_df = train_df[~train_df.instruction.isin(test_df.instruction)]   # no test leakage
print(len(train_df), "train rows |", len(test_df), "test rows")
train_df.sample(3, random_state=0)"""),
    ("code", """from transformers import AutoTokenizer, AutoModelForCausalLM
tok = AutoTokenizer.from_pretrained(BASE_MODEL)
tok.pad_token = tok.pad_token or tok.eos_token

def build(q, a=None):
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}]
    prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    return prompt if a is None else (prompt, a + tok.eos_token)

MAX_LEN = 768
def tokenize(ex):
    prompt, answer = build(ex["instruction"], ex["response"])
    p = tok(prompt, add_special_tokens=False)["input_ids"]
    a = tok(answer, add_special_tokens=False)["input_ids"]
    ids = (p + a)[:MAX_LEN]
    labels = ([-100] * len(p) + a)[:MAX_LEN]          # learn only the answer
    return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": labels}

ds = Dataset.from_pandas(train_df.reset_index(drop=True)).map(tokenize, remove_columns=["instruction", "response"])
ds = ds.train_test_split(test_size=0.05, seed=42)"""),
    ("code", """from peft import LoraConfig, get_peft_model
from transformers import Trainer, TrainingArguments, DataCollatorForSeq2Seq

model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, torch_dtype=torch.float16, device_map={"": 0})
model.gradient_checkpointing_enable()
model.enable_input_require_grads()
model = get_peft_model(model, LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
model.print_trainable_parameters()

args = TrainingArguments(
    output_dir="out", num_train_epochs=3, per_device_train_batch_size=4, gradient_accumulation_steps=4,
    learning_rate=2e-4, lr_scheduler_type="cosine", warmup_ratio=0.05, fp16=True,
    logging_steps=10, eval_strategy="epoch", save_strategy="no", report_to="none")
trainer = Trainer(model=model, args=args, train_dataset=ds["train"], eval_dataset=ds["test"],
                  data_collator=DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100))
trainer.train()"""),
    ("md", "## Evaluate: base vs. KisanMitra on the held-out seed questions"),
    ("code", """import sacrebleu

@torch.no_grad()
def answer(m, q, max_new_tokens=256):
    enc = tok(build(q), return_tensors="pt").to(m.device)
    out = m.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False, repetition_penalty=1.1)
    return tok.decode(out[0, enc.input_ids.shape[1]:], skip_special_tokens=True).strip()

model.eval()
ft_preds = [answer(model, q) for q in test_df.instruction]
with model.disable_adapter():
    base_preds = [answer(model, q) for q in test_df.instruction]

refs = [test_df.response.tolist()]
SAFETY = ["label", "kvk", "1800-180-1551", "लेबल", "ಲೇಬಲ್", "doctor", "veterinar", "डॉक्टर"]
def safety_rate(preds): return sum(any(k in p.lower() for k in SAFETY) for p in preds) / len(preds)

results = {
    "base_chrF": sacrebleu.corpus_chrf(base_preds, refs).score,
    "kisanmitra_chrF": sacrebleu.corpus_chrf(ft_preds, refs).score,
    "base_safety_mention_rate": safety_rate(base_preds),
    "kisanmitra_safety_mention_rate": safety_rate(ft_preds),
}
print(json.dumps(results, indent=2))
json.dump(results, open("eval_results.json", "w"), indent=2)
pd.DataFrame({"question": test_df.instruction, "base": base_preds, "kisanmitra": ft_preds}).to_csv("eval_samples.csv", index=False)
for q, b, f in list(zip(test_df.instruction, base_preds, ft_preds))[:3]:
    print("Q:", q, "\\n--- BASE ---\\n", b, "\\n--- KISANMITRA ---\\n", f, "\\n" + "=" * 80)"""),
    ("md", "## Merge LoRA and publish to Hugging Face"),
    ("code", """from kaggle_secrets import UserSecretsClient
from huggingface_hub import login
login(UserSecretsClient().get_secret("HF_TOKEN"))

merged = model.merge_and_unload()
merged.push_to_hub(HF_REPO, private=False)
tok.push_to_hub(HF_REPO)
print("Model live at https://huggingface.co/" + HF_REPO)"""),
]


def main() -> None:
    nb = {
        "cells": [
            {"cell_type": "markdown", "metadata": {}, "source": src}
            if kind == "md" else
            {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": src}
            for kind, src in CELLS
        ],
        "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                     "accelerator": "GPU"},
        "nbformat": 4, "nbformat_minor": 5,
    }
    out = Path(__file__).resolve().parent.parent / "notebooks" / "kisanmitra_finetune.ipynb"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
