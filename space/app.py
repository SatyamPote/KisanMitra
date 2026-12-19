"""KisanMitra demo for a free Hugging Face Space (CPU basic)."""
import os

import gradio as gr
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = os.environ.get("MODEL_ID", "YOUR_HF_USERNAME/KisanMitra-1.5B")
SYSTEM = (
    "You are KisanMitra, a friendly farm advisor for small and marginal farmers in India. "
    "Answer in the same language as the question, in short, practical steps. "
    "For pesticides, always tell the farmer to follow the label dose and wear protection. "
    "When unsure, suggest the nearest Krishi Vigyan Kendra (KVK) or the Kisan Call Centre (1800-180-1551)."
)

tok = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float32)
model.eval()


def chat(message, history):
    msgs = [{"role": "system", "content": SYSTEM}]
    for turn in history[-4:]:
        msgs.append({"role": turn["role"], "content": turn["content"]})
    msgs.append({"role": "user", "content": message})
    enc = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(enc, max_new_tokens=300, do_sample=False, repetition_penalty=1.1)
    return tok.decode(out[0, enc.shape[1]:], skip_special_tokens=True).strip()


gr.ChatInterface(
    chat,
    type="messages",
    title="KisanMitra: farm advisor in English, Hindi and Kannada",
    description="Ask about crop diseases, pests, soil, irrigation, livestock or government schemes. "
                "Advice is general; confirm with your KVK or call 1800-180-1551.",
    examples=[
        "My tomato leaves have brown spots with yellow rings. What is it?",
        "पीएम किसान की किस्त नहीं आई, क्या करूँ?",
        "ಮೆಕ್ಕೆಜೋಳದಲ್ಲಿ ಸೈನಿಕ ಹುಳು ಕಾಣಿಸಿದೆ. ಏನು ಮಾಡಬೇಕು?",
    ],
).launch()
