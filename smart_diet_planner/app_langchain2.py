import json
import argparse
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain, SimpleSequentialChain


# -------------------
# CLI argümanları
# -------------------
parser = argparse.ArgumentParser(description="Smart Diet Planner with LangChain")
parser.add_argument("--prompt", type=str, help="Kullanıcı isteği")
parser.add_argument("--temperature", type=float, default=0.7, help="Sampling temperature")
parser.add_argument("--top_p", type=float, default=1.0, help="Top-p nucleus sampling")
parser.add_argument("--max_tokens", type=int, default=500, help="Maximum tokens in response")
args = parser.parse_args()


user_input = args.prompt if args.prompt else input("Lütfen isteğinizi yazın: ")

# -------------------
# Chat Model (LangChain)
# -------------------
llm = ChatOpenAI(
    model_name="gpt-5-chat-latest",
    temperature=args.temperature,
    max_tokens=args.max_tokens,
    top_p=args.top_p  # artık model_kwargs kullanmana gerek yok
)

# -------------------
# Chain 1: Plan JSON
# -------------------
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

# -------------------
# Chain 2: Markdown Cevap
# -------------------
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
