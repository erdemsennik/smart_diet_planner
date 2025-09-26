import argparse
import json
from openai import OpenAI
import sys

# -----------------------------
# 1. Komut satırı argümanları
# -----------------------------
parser = argparse.ArgumentParser(description="Prompt Chaining Diet Planner")
parser.add_argument("--prompt", type=str, required=True, help="Kullanıcı isteği")
parser.add_argument("--temperature", type=float, default=0.7)
parser.add_argument("--top_p", type=float, default=0.9)
parser.add_argument("--max_tokens", type=int, default=500)
args = parser.parse_args()

# -----------------------------
# 2. OpenAI Client
# -----------------------------
client = OpenAI(api_key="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")

# -----------------------------
# 3. Chain 1 – Planlama
# -----------------------------
plan_prompt = f"""
Kullanıcı isteği: {args.prompt}

Görev: Bu isteği adım adım plana çevir.
JSON formatında üret:
- steps: 3-6 kısa adım
- assumptions
- success_criteria
Sadece JSON döndür.
"""

response_plan = client.chat.completions.create(
    model="gpt-5-chat-latest",
    messages=[{"role": "user", "content": plan_prompt}],
    temperature=args.temperature,
    top_p=args.top_p,
    max_tokens=args.max_tokens
)

# -----------------------------
# 4. Yanıtı al
# -----------------------------
plan_text = response_plan.choices[0].message.content.strip()

# -----------------------------
# 5. Güvenli JSON parse
# -----------------------------
def safe_json_load(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None

plan_json = safe_json_load(plan_text)

if not plan_json:
    # JSON parse edilemezse, modeli düzeltmeye zorla
    repair_prompt = f"""
Aşağıdaki çıktıyı geçerli JSON'a çevir, sadece JSON döndür:
{plan_text}
"""
    repair_response = client.chat.completions.create(
        model="gpt-5-chat-latest",
        messages=[{"role": "user", "content": repair_prompt}],
        temperature=0,
        max_tokens=400
    )

    repair_text = repair_response.choices[0].message.content.strip()

    # JSON kısmını ayıkla
    start = repair_text.find("{")
    end = repair_text.rfind("}") + 1
    if start != -1 and end != -1 and start < end:
        json_part = repair_text[start:end]
        plan_json = safe_json_load(json_part)

    if not plan_json:
        print("⚠ JSON üretilemedi. Program sonlandırılıyor.")
        sys.exit(1)

print("\n--- PLAN (Chain 1 / JSON) ---")
print(json.dumps(plan_json, ensure_ascii=False, indent=2))

# -----------------------------
# 6. Chain 2 – Markdown Cevap
# -----------------------------
markdown_prompt = f"""
Planı kullanarak kullanıcıya yönelik nihai cevabı üret.
Plan:
{json.dumps(plan_json, ensure_ascii=False, indent=2)}

Cevap Markdown formatında olsun:
- Başlıklar
- Maddeler
- Kısa 'Next Steps' listesi
"""

response_markdown = client.chat.completions.create(
    model="gpt-5-chat-latest",
    messages=[{"role": "user", "content": markdown_prompt}],
    temperature=args.temperature,
    top_p=args.top_p,
    max_tokens=600
)

markdown_text = response_markdown.choices[0].message.content.strip()

print("\n--- NİHAİ CEVAP (Markdown) ---")
print(markdown_text)
