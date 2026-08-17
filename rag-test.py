#!/usr/bin/env python
# coding: utf-8

# In[1]:


from pydantic import BaseModel, Field
from typing import List

class PregnancyFAQ(BaseModel):
    id: str = Field(description="Unique ID, e.g. preg-001")
    trimester: str = Field(description="First, Second, Third, All")
    category: str = Field(description="Nutrition, Symptoms, Exercise, Medications, Labor, Mental Health, etc.")
    question: str = Field(description="A common pregnancy question")
    answer: str = Field(description="A detailed evidence-based answer")
    warning_signs: str = Field(description="When to contact a healthcare provider")
    keywords: List[str] = Field(description="Search keywords")

class PregnancyDataset(BaseModel):
    faqs: List[PregnancyFAQ]


# In[3]:


from openai import OpenAI
import pandas as pd

openai_client = OpenAI()

prompt = """
Generate 100 pregnancy FAQ entries.

Requirements:
- Cover all three trimesters.
- Include common symptoms.
- Nutrition.
- Safe medications.
- Exercise.
- Prenatal care.
- Mental health.
- Warning signs.
- Labor and delivery.
- Postpartum recovery.
- Breastfeeding.
- Include medically accurate information.
- Mention when someone should contact a healthcare provider.
- Do not include misinformation.
""".strip()

response = openai_client.responses.parse(
    model="gpt-5.4-mini",
    input=[{"role": "user", "content": prompt}],
    text_format=PregnancyDataset,
)

dataset = response.output_parsed
df = pd.DataFrame([faq.model_dump() for faq in dataset.faqs])
df.to_csv("data/data.csv", index=False)
print(f"Generated {len(df)} faqs")


# In[4]:


import pandas as pd
from minsearch import Index

df = pd.read_csv("data/data.csv")
documents = df.to_dict(orient="records")

index = Index(
    text_fields=[
        "trimester",
        "category",
        "question",
        "answer",
        "warning_signs",
        "keywords",
    ],
    keyword_fields=["id"]
)

index.fit(documents)


# In[5]:


def search(query):
    boost = {}

    results = index.search(
        query=query,
        filter_dict={},
        boost_dict=boost,
        num_results=10
    )

    return results


# In[6]:


prompt_template = """
You are a helpful pregnancy assistant.

Answer the QUESTION using ONLY the information provided in the CONTEXT.

If the answer cannot be found in the CONTEXT, say:
"I don't have enough information in my knowledge base to answer that."

If the question involves emergency symptoms or requires personalized medical advice, recommend contacting a healthcare professional or seeking emergency care when appropriate.

QUESTION:
{question}

CONTEXT:
{context}
""".strip()

entry_template = """
Category: {category}
Trimester: {trimester}

Question:
{question}

Answer:
{answer}

Warning Signs:
{warning_signs}

Keywords:
{keywords}
""".strip()

def build_prompt(query, search_results):
    context = ""

    for doc in search_results:
        context = context + entry_template.format(**doc) + "\n\n"

    prompt = prompt_template.format(question=query, context=context).strip()
    return prompt


# In[7]:


from openai import OpenAI

openai_client = OpenAI()

def llm(prompt, model="gpt-5.4-mini"):
    response = openai_client.responses.create(
        model=model,
        input=[{"role": "user", "content": prompt}]
    )

    return response.output_text


# In[8]:


def rag(query, model="gpt-5.4-mini"):
    search_results = search(query)
    prompt = build_prompt(query, search_results)
    answer = llm(prompt, model=model)
    return answer


# In[9]:


question = "Is it okay to drink coffee during pregnancy?"
answer = rag(question)
print(answer)


# In[ ]:


prompt1_template = """
You are generating evaluation questions for a pregnancy assistant.

Given the pregnancy information below, generate 3 different questions that a pregnant person might ask that would be answered by this information.

Requirements:
- Use natural language.
- Make each question different.
- Do not copy the original question exactly.
- The questions should all retrieve this document in a RAG system.

Return ONLY a JSON array.

Each object must contain:
- "id"
- "question"

Category: {category}
Trimester: {trimester}

Question:
{question}

Answer:
{answer}

Warning signs:
{warning_signs}
""".strip()

from tqdm.auto import tqdm
import json

df = pd.read_csv("data/data.csv")

results = []

for _, row in tqdm(df.iterrows(), total=len(df)):
    prompt = prompt1_template.format(**row.to_dict())
    response = openai_client.responses.create(
        model="gpt-5.4-mini",
        input=[{"role": "user", "content": prompt}]
    )
    questions = json.loads(response.output_text)
    for q in questions:
        q["id"] = row["id"]
        results.append(q)

df_questions = pd.DataFrame(results)
df_questions.to_csv("data/ground-truth-retrieval.csv", index=False)

