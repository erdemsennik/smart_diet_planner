import os
import argparse
from langchain_openai import ChatOpenAI
from langchain_community.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain, SimpleSequentialChain

# API key
os.environ["OPENAI_API_KEY"] = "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"  # kendi key

# CLI
parser = argparse.ArgumentParser(description="Smart Diet Planner")
parser.add_argument("--prompt", type=str, help="Kullanıcı isteği")
parser.add_argument("--temperature", type=float, default=0.7, help="Sampling temperature")
parser.add_argument("--top_p", type=float, default=1.0, help="Top-p nucleus sampling")
parser.add_argument("--max_tokens", type=int, default=500, help="Maximum tokens in response")
args = parser.parse_args()

if args.prompt:
    user_input = args.prompt
else:
    user_input = input("Lütfen isteğinizi yazın: ")

# -------------------
# Model
# -------------------
llm = ChatOpenAI(
    model_name="gpt-5-chat-latest",
    temperature=args.temperature,
    max_tokens=args.max_tokens,
    model_kwargs={"top_p": args.top_p}  # top_p artık burada
)

# Chain 1: JSON plan
plan_prompt = ChatPromptTemplate.from_template("""
Kullanıcının isteğini adım adım JSON planına çevir.
İstek: {user_input}
JSON formatı:
{{
  "steps": [...],
  "assumptions": [...],
  "success_criteria": [...]
}}
""")

plan_chain = LLMChain(llm=llm, prompt=plan_prompt, output_key="plan_json")

# Chain 2: Markdown cevap

markdown_prompt = ChatPromptTemplate.from_template("""
Aşağıdaki JSON planı kullanarak kullanıcıya okunabilir Markdown cevabı hazırla.
Plan: {plan_json}
""")

markdown_chain = LLMChain(llm=llm, prompt=markdown_prompt, output_key="markdown_output")

# -------------------
# Zinciri birleştir
# -------------------
overall_chain = SimpleSequentialChain(chains=[plan_chain, markdown_chain], verbose=True)

# -------------------
# Çalıştır
# -------------------
result = overall_chain.run(user_input)
print("\n=== Nihai Cevap ===\n")
print(result)