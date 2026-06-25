import json
import tomllib
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

SLIDE_PROMPT = PromptTemplate(
    input_variables=["topic", "num_slides", "num_bullets"],
    template="""You are a professional presentation designer.
Generate a structured presentation on: {topic}
Number of slides: {num_slides} (including title slide)
Bullets per content slide: {num_bullets} (max 10 words each)

Return ONLY valid JSON, no extra text, no markdown:
{{
  "slides": [
    {{"type": "title", "title": "...", "subtitle": "..."}},
    {{"type": "content", "heading": "...", "bullets": ["..."]}}
  ]
}}

Rules:
- First slide: type "title" only
- All others: type "content" only
- No markdown, no explanation, JSON only
"""
)

def load_secrets(path=".streamlit/secrets.toml"):
    with open(path, "rb") as f:
        return tomllib.load(f)

def build_chain(secrets):
    llm = ChatOpenAI(
        model=secrets["CEREBRAS_MODEL"],
        api_key=secrets["CEREBRAS_API_KEY"],
        base_url=secrets["CEREBRAS_BASE_URL"],
        temperature=float(secrets["LLM_TEMPERATURE"])
    )
    return SLIDE_PROMPT | llm

def generate_slide_data(topic, num_slides, num_bullets, secrets):
    chain = build_chain(secrets)
    response = chain.invoke({"topic": topic, "num_slides": num_slides, "num_bullets": num_bullets})
    text = response.content.strip().replace("```json", "").replace("```", "").strip()
    return json.loads(text)["slides"]

if __name__ == "__main__":
    secrets = load_secrets()
    slides = generate_slide_data("Machine Learning", num_slides=5, num_bullets=4, secrets=secrets)
    for s in slides:
        print(s)