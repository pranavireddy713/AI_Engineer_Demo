# AI Engineer Intelligence Pipeline

## Overview

This project is an AI intelligence ingestion pipeline that collects,
normalizes, enriches, and resolves information from AI startups,
AI products, research papers, jobs, and AI news.

## Features

- Web crawling and data collection
- Research paper collection
- AI startup discovery
- AI product discovery
- AI job monitoring
- AI news monitoring
- LLM-based extraction
- Gemini → Groq → DeepSeek fallback
- Large-payload chunking
- 429 retry with exponential backoff and jitter
- Entity resolution and deduplication
- Google Sheets output

## Data Sources

- arXiv
- Papers with Code
- Y Combinator
- AI product sources
- Greenhouse job boards
- AI news sources

## Output

The pipeline produces:

- AI startup records
- AI product records
- Research paper records
- Fresh AI jobs
- Fresh AI news
- Entity mapping log

## Architecture

The pipeline follows:

Source → Crawler → Raw Data → LLM Extraction
→ Entity Resolution → Validation → Google Sheets

## LLM Fallback

The pipeline uses multiple LLM providers with fallback:

Gemini
↓
Groq
↓
DeepSeek

If one provider fails, the next provider is attempted.

## Error Handling

### 413 Payload Too Large

Large text is divided into smaller chunks before being
sent to the LLM.

### 429 Rate Limit

Requests use exponential backoff with random jitter
before retrying.

## Entity Resolution

Different representations of the same entity are mapped
to a canonical name.

Examples:

Open AI → OpenAI

OpenAI, Inc. → OpenAI

Anthropic, Inc. → Anthropic

## Job Freshness

Jobs are filtered using their publication timestamp.
Only jobs published within the required 24-hour window
are included in the fresh jobs output.

## Scalability

The crawler can be scaled by increasing workers,
queue capacity, and infrastructure resources while
keeping the processing pipeline modular.

## Security

API keys are stored in environment variables and are
excluded from Git using `.gitignore`.

## Google Sheets

The final data is organized into six tabs:

1. Startups
2. Products
3. Research Papers
4. Jobs
5. News
6. Entity Mapping Log

## Author

AI Engineer Trial Submission