# GraphRAG Setup Guide

Complete setup instructions for the GraphRAG system.

## Step-by-Step Installation

### 1. System Requirements

- **Python**: 3.8 or higher
- **Docker**: For running Memgraph
- **Memory**: At least 4GB RAM recommended
- **Storage**: 2GB for dependencies and models

### 2. Install Memgraph

Memgraph is required for graph storage.

#### Option A: Docker (Recommended)

```bash
# Pull and run Memgraph Platform
docker run -d -p 7687:7687 -p 7444:7444 \
  --name memgraph \
  memgraph/memgraph-platform

# Verify it's running
docker ps | grep memgraph
```

#### Option B: Native Installation

Follow instructions at: [https://memgraph.com/docs/getting-started](https://memgraph.com/docs/getting-started)

### 3. Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip
```

### 4. Install Python Dependencies

```bash
# Install all required packages
pip install -r requirements.txt

# This will install:
# - Graph database client (gqlalchemy)
# - Vector store client (pinecone)
# - LLM client (groq)
# - Document processors (pypdf, python-docx, etc.)
# - Web scraping tools (beautifulsoup4, selenium, playwright)
# - And more...
```

### 5. Install Additional Components

#### SpaCy Language Model (Optional)

```bash
python -m spacy download en_core_web_sm
```

#### Playwright Browsers (For Web Scraping)

```bash
playwright install chromium
```

### 6. Get API Keys

#### Pinecone

1. Sign up at [https://www.pinecone.io/](https://www.pinecone.io/)
2. Create a new project
3. Get your API key from the dashboard
4. Note your environment (e.g., `us-east-1-aws`)

#### Groq

1. Sign up at [https://console.groq.com/](https://console.groq.com/)
2. Generate an API key
3. Note the available models (e.g., `mixtral-8x7b-32768`)

### 7. Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit .env file
nano .env  # or use your preferred editor
```

**Minimum Required Configuration:**

```bash
# Pinecone (Required)
PINECONE_API_KEY=your_actual_pinecone_key_here
PINECONE_ENVIRONMENT=us-east-1-aws
PINECONE_INDEX_NAME=graphrag-embeddings

# Groq (Required)
GROQ_API_KEY=your_actual_groq_key_here
GROQ_MODEL=mixtral-8x7b-32768

# Memgraph (Default values usually work)
MEMGRAPH_HOST=localhost
MEMGRAPH_PORT=7687
```

### 8. Test Installation

```bash
# Create a test script
cat > test_setup.py << 'EOF'
from graphrag import GraphRAG
from loguru import logger

logger.info("Testing GraphRAG setup...")

try:
    graph_rag = GraphRAG()
    logger.success("✓ GraphRAG initialized successfully!")

    stats = graph_rag.get_statistics()
    logger.info(f"Graph stats: {stats['graph']}")
    logger.info(f"Vector store stats: {stats['vector_store']}")

    logger.success("✓ All components working!")
except Exception as e:
    logger.error(f"✗ Setup test failed: {e}")
    logger.error("Please check your configuration and API keys")
EOF

# Run test
python test_setup.py
```

### 9. Verify Components

```bash
# Check Memgraph connection
docker exec -it memgraph mgconsole

# In mgconsole, run:
# MATCH (n) RETURN count(n);
# (Should return 0 if empty)
# Type :quit to exit
```

## Common Issues and Solutions

### Issue: Memgraph Connection Failed

```bash
# Check if Memgraph is running
docker ps | grep memgraph

# Check logs
docker logs memgraph

# Restart if needed
docker restart memgraph

# Try different port mapping if 7687 is in use
docker run -d -p 7688:7687 -p 7445:7444 memgraph/memgraph-platform
# Then update MEMGRAPH_PORT=7688 in .env
```

### Issue: Pinecone API Key Invalid

```
Error: Invalid API key or environment
```

**Solution:**
1. Verify your API key at [https://app.pinecone.io/](https://app.pinecone.io/)
2. Check your environment matches (e.g., `us-east-1-aws`)
3. Ensure no extra spaces in `.env` file

### Issue: Groq Rate Limit

```
Error: Rate limit exceeded
```

**Solution:**
- Groq has rate limits on free tier
- Add delays between requests
- Reduce batch sizes
- Consider upgrading your Groq plan

### Issue: Import Errors

```
ModuleNotFoundError: No module named 'xyz'
```

**Solution:**
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall

# Or install specific missing package
pip install xyz
```

### Issue: Playwright Browsers Not Found

```
Error: Executable doesn't exist at /path/to/browser
```

**Solution:**
```bash
playwright install chromium
```

## Directory Structure

After setup, your directory should look like:

```
Graphrag-/
├── .env                    # Your configuration (DO NOT COMMIT)
├── .env.example            # Configuration template
├── config.py               # Configuration loader
├── requirements.txt        # Python dependencies
├── graphrag.py            # Main GraphRAG interface
├── src/
│   ├── graphrag/          # Core GraphRAG modules
│   ├── pipeline/          # Data processing pipeline
│   ├── scraper/           # Web scraping
│   └── models/            # Data models
├── examples/              # Usage examples
└── README.md              # Documentation
```

## Next Steps

After successful installation:

1. **Try Basic Example**
   ```bash
   cd examples
   python basic_usage.py
   ```

2. **Ingest Your Data**
   ```python
   from graphrag import GraphRAG

   graph_rag = GraphRAG()
   graph_rag.ingest_directory("path/to/your/documents")
   ```

3. **Start Querying**
   ```python
   result = graph_rag.query("Your question here")
   print(result.answer)
   ```

## Production Deployment

For production use:

1. **Use Environment Variables**
   - Set in your deployment platform
   - Never commit `.env` file

2. **Scale Memgraph**
   - Use Memgraph Cloud or dedicated server
   - Configure connection pooling

3. **Monitor Resources**
   - Set up logging
   - Monitor API rate limits
   - Track memory usage

4. **Secure API Keys**
   - Use secrets management
   - Rotate keys regularly
   - Limit key permissions

## Getting Help

If you encounter issues:

1. Check this guide first
2. Review error messages carefully
3. Check component documentation:
   - [Memgraph Docs](https://memgraph.com/docs)
   - [Pinecone Docs](https://docs.pinecone.io/)
   - [Groq Docs](https://console.groq.com/docs)
4. Open an issue on GitHub

---

**You're ready to use GraphRAG!** 🚀
