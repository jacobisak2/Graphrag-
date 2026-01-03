# GraphRAG Quick Start Guide

Get up and running with GraphRAG in 5 minutes!

## Prerequisites

- Python 3.8+
- Docker (for Memgraph)
- Pinecone API key
- Groq API key

## Quick Setup

### 1. Start Memgraph

```bash
docker run -d -p 7687:7687 -p 7444:7444 memgraph/memgraph-platform
```

### 2. Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
playwright install chromium
```

### 3. Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit .env and add your API keys
PINECONE_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
```

### 4. Test Setup

```bash
python test_setup.py
```

If all tests pass, you're ready!

## Usage Examples

### Ingest Documents

```python
from graphrag import GraphRAG

# Initialize
rag = GraphRAG()

# Ingest a file
rag.ingest_file("document.pdf")

# Ingest a directory
rag.ingest_directory("./documents")
```

### Scrape a Website

```python
# Scrape single page
rag.ingest_url("https://example.com")

# Scrape recursively
rag.ingest_url("https://example.com/docs", recursive=True)
```

### Query the System

```python
# Ask a question
result = rag.query("What is the main topic?")
print(result.answer)

# Simple query
answer = rag.ask("Explain the concept")
print(answer)
```

### Command Line Interface

```bash
# Ingest a file
python cli.py ingest -f document.pdf

# Ingest directory
python cli.py ingest -d ./documents -r

# Query
python cli.py query "What is GraphRAG?" --show-sources

# Get statistics
python cli.py stats
```

## Docker Deployment

```bash
# Start with docker-compose
docker-compose up -d

# Run commands
docker-compose run graphrag python cli.py stats
```

## Next Steps

- Read the full [README.md](README.md)
- Check [SETUP.md](SETUP.md) for detailed setup
- Try [examples/](examples/) for more use cases
- Explore the API in [graphrag.py](graphrag.py)

## Troubleshooting

### Memgraph won't start
```bash
docker restart memgraph
```

### Import errors
```bash
pip install -r requirements.txt --force-reinstall
```

### API errors
- Check your API keys in `.env`
- Verify API quota/limits
- Check network connectivity

## Getting Help

- Review error messages
- Check logs
- See full documentation
- Open an issue on GitHub

---

Happy GraphRAG-ing! 🚀
