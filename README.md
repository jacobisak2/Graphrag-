# GraphRAG: Graph-based Retrieval Augmented Generation

A comprehensive GraphRAG implementation combining **Memgraph** for graph storage, **Pinecone** for semantic search, and **Groq/OpenRouter** for LLM operations. This system features an advanced data pipeline for document processing and web scraping capabilities.

## Features

- 🔍 **Hybrid Search**: Combines semantic search (Pinecone) with graph traversal (Memgraph)
- 🤖 **LLM Integration**: Supports Groq (fast inference) and OpenRouter (access to multiple models including Claude, GPT-4, etc.)
- 📚 **Multi-format Support**: PDF, DOCX, PPTX, TXT, MD, HTML
- 🌐 **Web Scraping**: Advanced scraping with recursive crawling and sitemap support
- 🔗 **Knowledge Graph**: Automatic entity and relationship extraction
- ⚡ **Parallel Processing**: Multi-threaded document processing
- 📊 **Rich Querying**: Entity exploration, topic analysis, and similarity search

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         GraphRAG System                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Document   │    │     Web      │    │    Query     │  │
│  │   Pipeline   │───▶│   Scraper    │───▶│    Engine    │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                    │                    │          │
│         ▼                    ▼                    ▼          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                 Core Components                       │  │
│  │                                                        │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐              │  │
│  │  │Memgraph │  │Pinecone │  │  Groq   │              │  │
│  │  │ (Graph) │  │(Vectors)│  │  (LLM)  │              │  │
│  │  └─────────┘  └─────────┘  └─────────┘              │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Installation

### Prerequisites

1. **Memgraph Database**
   ```bash
   # Using Docker
   docker run -p 7687:7687 -p 7444:7444 memgraph/memgraph-platform
   ```

2. **Python 3.8+**
   ```bash
   python --version
   ```

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Graphrag-
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download spaCy model (optional, for advanced NLP)**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Install Playwright browsers (for web scraping)**
   ```bash
   playwright install
   ```

### Configuration

1. **Copy environment template**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file with your API keys**

   **Option A: Using Groq (default)**
   ```bash
   LLM_PROVIDER=groq
   PINECONE_API_KEY=your_pinecone_api_key
   GROQ_API_KEY=your_groq_api_key
   ```

   **Option B: Using OpenRouter**
   ```bash
   LLM_PROVIDER=openrouter
   PINECONE_API_KEY=your_pinecone_api_key
   OPENROUTER_API_KEY=your_openrouter_api_key
   OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
   ```

3. **Get API Keys**
   - **Pinecone**: [https://www.pinecone.io/](https://www.pinecone.io/)
   - **Groq**: [https://console.groq.com/](https://console.groq.com/)
   - **OpenRouter**: [https://openrouter.ai/](https://openrouter.ai/) - Access to Claude, GPT-4, Gemini, and more

## Quick Start

### Basic Usage

```python
from graphrag import GraphRAG

# Initialize system
graph_rag = GraphRAG()

# Ingest documents
graph_rag.ingest_file("document.pdf")
graph_rag.ingest_directory("./documents", recursive=True)

# Query the system
result = graph_rag.query("What is the main topic?")
print(result.answer)
print(f"Sources: {result.sources}")
```

### Web Scraping

```python
from graphrag import GraphRAG

graph_rag = GraphRAG()

# Scrape a single page
graph_rag.ingest_url("https://example.com")

# Recursive scraping (same domain)
graph_rag.ingest_url("https://example.com/docs", recursive=True)

# Scrape from sitemap
graph_rag.ingest_sitemap("https://example.com/sitemap.xml")

# Query scraped content
answer = graph_rag.ask("What does the website say about X?")
```

### Advanced Queries

```python
from graphrag import GraphRAG

graph_rag = GraphRAG()

# Entity search
entity_info = graph_rag.find_entity("machine learning")
print(entity_info)

# Topic exploration
topic = graph_rag.explore_topic("artificial intelligence", depth=2)
print(topic)

# Similar documents
similar = graph_rag.find_similar_documents("deep learning", top_k=5)
for doc in similar:
    print(f"{doc['title']} - Score: {doc['avg_score']}")

# System statistics
stats = graph_rag.get_statistics()
print(stats)
```

## Usage Examples

See the `examples/` directory for detailed examples:

- `basic_usage.py` - Basic operations and queries
- `web_scraping_example.py` - Web scraping demonstrations
- `advanced_pipeline.py` - Advanced pipeline features

Run examples:
```bash
cd examples
python basic_usage.py
```

## API Reference

### GraphRAG Class

#### Ingestion Methods

- `ingest_file(file_path, extract_entities=True)` - Ingest a single file
- `ingest_directory(directory, recursive=True, extract_entities=True)` - Ingest directory
- `ingest_url(url, extract_entities=True, recursive=False)` - Scrape and ingest URL
- `ingest_sitemap(sitemap_url, extract_entities=True)` - Ingest from sitemap

#### Query Methods

- `query(question, top_k=10, use_graph_context=True, use_query_expansion=True)` - Full query with options
- `ask(question)` - Simple Q&A interface
- `find_entity(entity_name)` - Find entity information
- `explore_topic(topic, depth=2)` - Explore topic relationships
- `find_similar_documents(query, top_k=5)` - Find similar documents

#### Utility Methods

- `get_statistics()` - Get system statistics
- `clear_all()` - Clear all data (use with caution!)

## Configuration Options

Edit `config.py` or set environment variables:

### Memgraph Settings
- `MEMGRAPH_HOST` - Memgraph host (default: localhost)
- `MEMGRAPH_PORT` - Memgraph port (default: 7687)

### Pinecone Settings
- `PINECONE_API_KEY` - Your Pinecone API key (required)
- `PINECONE_ENVIRONMENT` - Pinecone environment (default: us-east-1-aws)
- `PINECONE_INDEX_NAME` - Index name (default: graphrag-embeddings)

### LLM Provider Settings
- `LLM_PROVIDER` - Choose "groq" or "openrouter" (default: groq)

#### Groq Settings (if using groq)
- `GROQ_API_KEY` - Your Groq API key (required for groq)
- `GROQ_MODEL` - Model to use (default: mixtral-8x7b-32768)

#### OpenRouter Settings (if using openrouter)
- `OPENROUTER_API_KEY` - Your OpenRouter API key (required for openrouter)
- `OPENROUTER_MODEL` - Model to use (default: anthropic/claude-3.5-sonnet)
  - Available models: anthropic/claude-3.5-sonnet, openai/gpt-4, google/gemini-pro, and many more
- `OPENROUTER_BASE_URL` - API endpoint (default: https://openrouter.ai/api/v1)

### Embedding Settings
- `EMBEDDING_MODEL` - Sentence transformer model (default: all-MiniLM-L6-v2)
- `EMBEDDING_DIMENSION` - Embedding dimension (default: 384)
- `CHUNK_SIZE` - Text chunk size (default: 512)
- `CHUNK_OVERLAP` - Chunk overlap (default: 50)

### Processing Settings
- `BATCH_SIZE` - Batch size for embeddings (default: 32)
- `MAX_WORKERS` - Max parallel workers (default: 4)

### Scraping Settings
- `SCRAPING_MAX_DEPTH` - Max crawl depth (default: 3)
- `SCRAPING_MAX_PAGES` - Max pages to scrape (default: 100)
- `SCRAPING_DELAY` - Delay between requests in seconds (default: 1.0)

## Architecture Details

### Components

1. **Memgraph Client** (`src/graphrag/memgraph_client.py`)
   - Graph database operations
   - Entity and relationship management
   - Graph traversal queries

2. **Vector Store** (`src/graphrag/vector_store.py`)
   - Pinecone integration
   - Semantic search
   - Embedding generation

3. **LLM Client** (`src/graphrag/llm_client.py`)
   - Groq and OpenRouter API integration
   - Entity extraction
   - Answer generation
   - Query expansion

4. **Data Pipeline** (`src/pipeline/`)
   - Document loading (PDF, DOCX, PPTX, etc.)
   - Text splitting and chunking
   - Parallel processing

5. **Web Scraper** (`src/scraper/web_scraper.py`)
   - Single page scraping
   - Recursive crawling
   - Sitemap parsing
   - Async support

6. **Query Engine** (`src/graphrag/query_engine.py`)
   - Hybrid search (semantic + graph)
   - Query expansion
   - Entity-aware answering
   - Topic exploration

### Data Flow

1. **Ingestion**:
   - Documents/URLs → Document Loader → Text Chunks
   - Chunks → Vector Embeddings → Pinecone
   - Chunks → Entity Extraction → Knowledge Graph (Memgraph)

2. **Querying**:
   - Question → Query Expansion → Multiple Queries
   - Queries → Semantic Search (Pinecone) → Relevant Chunks
   - Question → Entity Extraction → Graph Traversal (Memgraph)
   - Combined Context → LLM (Groq) → Answer

## Performance Tips

1. **Batch Processing**: Use `ingest_directory()` for multiple files
2. **Entity Extraction**: Disable for faster ingestion if not needed
3. **Chunk Size**: Adjust based on your documents (smaller for precise retrieval)
4. **Max Workers**: Increase for faster parallel processing
5. **Query Expansion**: Disable for faster queries when not needed

## Troubleshooting

### Memgraph Connection Issues
```bash
# Check if Memgraph is running
docker ps | grep memgraph

# Restart Memgraph
docker restart <memgraph-container-id>
```

### Pinecone Index Issues
```python
# Clear and recreate index
graph_rag.vector_store.clear_index()
```

### Out of Memory
- Reduce `BATCH_SIZE`
- Reduce `MAX_WORKERS`
- Process documents in smaller batches

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Acknowledgments

- **Memgraph** - Graph database platform
- **Pinecone** - Vector database
- **Groq** - Fast LLM inference
- **OpenRouter** - Unified API for multiple LLM providers
- **SentenceTransformers** - Embedding models

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review example scripts

---

Built with ❤️ using Memgraph, Pinecone, Groq, and OpenRouter
