import os
import argparse
from langchain_community.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain, SimpleSequentialChain

# API key
os.environ["OPENAI_API_KEY"] = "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"  # kendi key

# CLI
parser = argparse.ArgumentParser(description="Smart Diet Planner")
parser.add_argument("--prompt", type=str, help="Kullanıcı isteği")
args = parser.parse_args()
if args.prompt:
    user_input = args.prompt
else:
    user_input = input("Lütfen isteğinizi yazın: ")

# -------------------
# Model
# -------------------
llm = ChatOpenAI(model_name="gpt-5-chat-latest", temperature=0.7)

# Chain 1: JSON plan
plan_prompt = ChatPromptTemplate.from_template("""
Kullanıcının isteğini adım adım JSON planına çevir.
İstek: {user_input}
JSON formatı: {{ "steps": [...], "assumptions": [...], "success_criteria": [...] }}
""")
plan_chain = LLMChain(llm=llm, prompt=plan_prompt, output_key="plan_json")

# Chain 2: Markdown cevap
markdown_prompt = ChatPromptTemplate.from_template("""
Aşağıdaki JSON planı kullanarak kullanıcıya okunabilir Markdown cevabı hazırla.
Plan: {plan_json}
""")
markdown_chain = LLMChain(llm=llm, prompt=markdown_prompt, output_key="markdown_response")

# Zincirle
overall_chain = SimpleSequentialChain(chains=[plan_chain, markdown_chain], verbose=True)

# Çalıştır
response = overall_chain.run(user_input)

print("\n=== Nihai Cevap ===\n")
print(response)
