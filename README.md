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
- direnv for environment variables
- uv for dependency management

## How to start the project

1. Clone the repository:

```bash
git clone https://github.com/Akshathams/pregnancy-assistant.git
cd pregnancy-assitant

cp .env.template .env    # add your OPENAI_API_KEY
docker-compose up -d            # starts the app, postgres, and grafana
```

The app runs at http://localhost:5001, Grafana at http://localhost:3000.


##  Query the RAG - pregnancy assistant
```
curl -X POST http://localhost:5001/question \
  -H "Content-Type: application/json" \
  -d '{"question": "How much of caffeine is okay to consume during pregnancy?"}'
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
  data.csv                       # 1000 pregnancy FAQs (generated with ChatGPT)
  ground-truth-retrieval.csv     # Ground truth for retrieval evaluation
  rag-eval-gpt-4o-mini.csv       # RAG evaluation results
  rag-eval-gpt-4o.csv
notebooks/
  rag.ipynb                 # RAG flow and retrieval evaluation
grafana/
  init.py                        # Initializes Grafana datasource and dashboard
  dashboard.json                 # Dashboard configuration
docker-compose.yaml
Dockerfile
Pipfile
```


## Evaluation