# Copy-paste text for the submission form

**Project Title:** KisanMitra: a multilingual farm advisor built with Adaption

**Briefly describe your idea:**
KisanMitra is a small, multilingual AI farm advisor for India's small farmers. It answers questions on crop
diseases, pests, soil, irrigation, livestock and government schemes (PM-KISAN, PMFBY, KCC) in English, Hindi and
Kannada, with short practical steps and built-in safety guidance (label doses, protective gear, referrals to the KVK
and the Kisan Call Centre). I hand-wrote 50 expert seed Q&As and used Adaption's Adaptive Data to set quality rules
(Blueprint), expand the seeds into a large dataset, optimize quality and translate it into Indian languages. I then
LoRA fine-tuned Qwen2.5-1.5B-Instruct on a free Kaggle GPU and compared it with the base model on held-out questions.
The model is small enough to run cheaply, so it can reach farmers through a basic phone or a chatbot. The dataset,
model and demo are all open on Hugging Face and Kaggle.

---

## LinkedIn post (tag @Adaption and @HackCulture)

🌾 I built KisanMitra for the #AdaptiveIntelligenceChallenge by Adaption × HackCulture!

India's small farmers need fast, safe advice in their own language. General chatbots give long, English-only
answers and rarely mention safe pesticide use.

So I trained my own model:
✅ 50 hand-written expert farm Q&As (English, Hindi, Kannada)
✅ Expanded, quality-optimized and translated with Adaption's Adaptive Data
✅ Fine-tuned Qwen2.5-1.5B on a free Kaggle GPU
✅ Answers in the farmer's language, with safety steps and KVK / Kisan Call Centre referrals

📊 Results on held-out questions: [chrF base → KisanMitra] | [safety rate base → KisanMitra]

🤗 Model + demo: [HF link]
📓 Notebook + data: [Kaggle link]
💻 Code: [GitHub link]

@Adaption @HackCulture #AI #AgriTech #LLM #FineTuning #HuggingFace #BuildInPublic

## X post
Built KisanMitra 🌾, a small multilingual (EN/HI/KN) farm-advice LLM, for the #AdaptiveIntelligenceChallenge.
Seed data expanded and optimized with @adaptionlabs, then fine-tuned Qwen2.5-1.5B on a free Kaggle GPU.
Demo 👉 [HF Space link]
