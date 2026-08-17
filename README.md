# Pregnancy Assistant — RAG Application

A Retrieval-Augmented Generation (RAG) application that provides pregnancy-related answers using a curated knowledge base and OpenAI models.

## Problem 
Pregnancy involves a wide range of questions about symptoms, nutrition, exercise, prenatal care, trimester-specific changes, and potential warning signs.

The system is designed to help individuals:

- Quickly find information related to common pregnancy questions.
- Ask questions conversationally rather than searching through documents.
Get information relevant to different pregnancy stages and topics.
- Identify when a question involves warning signs or may require professional medical attention.
- Reduce the need to navigate through large amounts of general online information.

## Prerequisites
- Python 3.12
- Docker and Docker Compose
- OpenAI API key
- uv for dependency management

## How to start the project

1. Clone the repository:

```bash
git clone https://github.com/Akshathams/pregnancy-assistant.git
cd pregnancy-assitant

cp .env.template .env           # add your OPENAI_API_KEY
docker-compose up -d            # starts the app, postgres, and grafana
```

The app runs at http://localhost:5001, Grafana at http://localhost:3000.


##  Test the RAG - pregnancy assistant
#### Query the RAG
```
curl -X POST http://localhost:5001/question \
  -H "Content-Type: application/json" \
  -d '{"question": "How much of caffeine is okay to consume during pregnancy?"}'
```

```
curl -X POST http://localhost:5001/question \
  -H "Content-Type: application/json" \
  -d '{"question": "Is leg cramps normal during pregnancy??"}'
```
### send feedback
```
URL=http://localhost:5001
curl -X POST \
    -H "Content-Type: application/json" \
    -d '{"conversation_id": "...", "feedback": 1}' \
    ${URL}/feedback
```

## Monitoring
Grafana dashboard at http://localhost:3000 (login: admin / admin).

The dashboard tracks:

- Last 5 conversations (question, answer, relevance, timestamp)
- User feedback (+1 / -1 pie chart)
- Response relevance (gauge)
- OpenAI cost over time
- Token usage over time
- Model used (bar chart)
- Response time over time

## Knowledge Base

The application uses a domain-specific pregnancy knowledge base containing **1,000 question-and-answer pairs**.


---

## Architecture

The application follows a simple RAG pipeline:

```text
                    User Question
                          │
                          ▼
                  ┌───────────────┐
                  │   Retriever   │
                  │               │
                  │ index.search()│
                  └───────┬───────┘
                          │
                   Top 10 results
                          │
                          ▼
                  ┌───────────────┐
                  │ Prompt Builder│
                  │               │
                  │ Question +    │
                  │ Retrieved     │
                  │ Context       │
                  └───────┬───────┘
                          │
                          ▼
                  ┌───────────────┐
                  │  OpenAI LLM   │
                  │               │
                  │ gpt-5.4-mini  │
                  └───────┬───────┘
                          │
                          ▼
                    Generated Answer
                          │
                          ▼
                  ┌───────────────┐
                  │  Relevance    │
                  │  Evaluation   │
                  └───────────────┘
                          │
                          ▼
                Answer + Metrics + Cost


```

## Project structure
```
pregnancy_assistant/
  app.py          # Flask API - main entrypoint
  rag.py          # RAG logic: retrieval + prompt building
  ingest.py       # Loads data into the in-memory search index
  db.py           # Logs requests and responses to PostgreSQL
data/
  data.csv                        # 1000 pregnancy FAQs (generated with ChatGPT)
  ground-truth-retrieval.csv      # Ground truth for retrieval evaluation
  rag-eval-gpt-5.4-mini.csv       # RAG evaluation results
notebooks/
  rag.ipynb                       # RAG flow and retrieval evaluation
grafana/
  dashboards/                        
    dashboard.json                   # Dashboard configuration
  provisioning/                      # Initializes Grafana datasource and dashboard
    dashborads/dashboards.yml
    datasources/datasource.yml        
docker-compose.yaml
Dockerfile
entrypoint.sh     #starts app.py and db.py
```


## Evaluation

RAG Retrieval Evaluation

The retriever was evaluated using **Hit Rate** and **Mean Reciprocal Rank (MRR)** across different values of `K`.

| K  | Hit Rate | MRR    |
|----|----------|--------|
| 1  | 0.2017   | 0.2017 |
| 3  | 0.3987   | 0.2871 |
| 5  | 0.5037   | 0.3109 |
| 10 | **0.6347** | **0.3283** |
| 20 | **0.6347** | **0.3283** |


## RAG Answer Relevance Evaluation

The generated answers were evaluated on a random sample of **200 questions** using an LLM-based evaluator. Each response was classified as `RELEVANT`, `PARTLY_RELEVANT`, or `NON_RELEVANT` based on how well it addressed the question.

| Relevance | Percentage | Count |
|---|---:|---:|
| **RELEVANT** | **80.5%** | **161** |
| PARTLY_RELEVANT | 7.0% | 14 |
| NON_RELEVANT | 12.5% | 25 |
| **Total** | **100%** | **200** |