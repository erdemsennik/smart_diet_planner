import json
import argparse
from openai import OpenAI

# -------------------
# CLI argümanları
# -------------------
parser = argparse.ArgumentParser(description="Smart Diet Planner")
parser.add_argument("--prompt", type=str, help="Kullanıcı isteği")
parser.add_argument("--temperature", type=float, default=0.7, help="Sampling temperature")
parser.add_argument("--top_p", type=float, default=1.0, help="Top-p nucleus sampling")
parser.add_argument("--max_tokens", type=int, default=500, help="Maximum tokens in response")
args = parser.parse_args()

# -------------------
# OpenAI client
# -------------------
client = OpenAI(api_key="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")

# Kullanıcı isteği
user_input = args.prompt if args.prompt else input("Lütfen isteğinizi yazın: ")

# -------------------
# Chain 1: JSON Plan
# -------------------
plan_prompt = f"""
Kullanıcının isteğini adım adım JSON planına çevir.
İstek: {user_input}
JSON formatı:
{{
  "steps": [...],
  "assumptions": [...],
  "success_criteria": [...]
}}
"""

plan_response = client.chat.completions.create(
    model="gpt-5-chat-latest",
    messages=[{"role": "user", "content": plan_prompt}],
    temperature=args.temperature,
    top_p=args.top_p,
    max_tokens=args.max_tokens
)

plan_text = plan_response.choices[0].message.content.strip()

# JSON parse etme
try:
    plan_json = json.loads(plan_text)
except:
    # Basit repair: ilk { ve son } arasını al
    start = plan_text.find("{")
    end = plan_text.rfind("}") + 1
    plan_json = json.loads(plan_text[start:end])

# -------------------
# Chain 2: Markdown
# -------------------
markdown_prompt = f"""
Aşağıdaki JSON planı kullanarak kullanıcıya okunabilir Markdown cevabı hazırla.
Plan: {json.dumps(plan_json, ensure_ascii=False)}
"""

markdown_response = client.chat.completions.create(
    model="gpt-5-chat-latest",
    messages=[{"role": "user", "content": markdown_prompt}],
    temperature=args.temperature,
    top_p=args.top_p,
    max_tokens=args.max_tokens
)

# -------------------
# Çıktı
# -------------------
print("\n=== Nihai Cevap ===\n")
print(markdown_response.choices[0].message.content.strip())
