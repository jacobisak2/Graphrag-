# GraphRAG Setup for Termux and Acode

This guide will help you set up and use GraphRAG on your Android device using Termux and Acode.

## Prerequisites

1. **Termux** - Terminal emulator for Android
2. **Acode** - Code editor for Android
3. **Internet connection** - For API calls

## Quick Setup Guide

### Step 1: Install Python in Termux

```bash
pkg update && pkg upgrade
pkg install python git
```

### Step 2: Clone the Repository

```bash
cd ~
git clone <repository-url>
cd Graphrag-
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

Note: Some packages may take time to install on mobile devices. Be patient.

### Step 4: Configure with OpenRouter

1. Create your `.env` file:
```bash
cp .env.example .env
```

2. Open the `.env` file in Acode and edit it:

```bash
# LLM Provider - Use OpenRouter for best mobile experience
LLM_PROVIDER=openrouter

# OpenRouter Configuration
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet

# Pinecone Configuration
PINECONE_API_KEY=your_pinecone_api_key_here

# Memgraph (optional - skip if not using)
MEMGRAPH_HOST=localhost
MEMGRAPH_PORT=7687
```

### Step 5: Get Your API Keys

#### OpenRouter API Key
1. Visit: https://openrouter.ai/
2. Sign up for an account
3. Go to Keys section
4. Create a new API key
5. Copy and paste it into your `.env` file

#### Pinecone API Key
1. Visit: https://www.pinecone.io/
2. Sign up for free account
3. Copy your API key from dashboard
4. Paste it into your `.env` file

## Why OpenRouter?

OpenRouter is recommended for Termux/mobile use because:

- ✅ **Multiple Models**: Access Claude, GPT-4, Gemini, and more from one API
- ✅ **Pay-as-you-go**: Only pay for what you use
- ✅ **No special setup**: Works out of the box
- ✅ **Free tier available**: Test before committing
- ✅ **Reliable**: Good for mobile connections

## Available Models on OpenRouter

Edit `OPENROUTER_MODEL` in your `.env` file to use different models:

### Recommended Models:
- `anthropic/claude-3.5-sonnet` - Best overall (default)
- `openai/gpt-4-turbo` - Strong reasoning
- `google/gemini-pro` - Fast and capable
- `meta-llama/llama-3-70b-instruct` - Open source, cost-effective
- `mistralai/mixtral-8x7b-instruct` - Good balance of speed and quality

### Budget Options:
- `anthropic/claude-3-haiku` - Fastest Claude model
- `openai/gpt-3.5-turbo` - Affordable GPT model
- `google/gemini-flash` - Very fast responses

## Basic Usage

### 1. Test Your Setup

```python
python -c "from config import settings; print('Config loaded!')"
```

### 2. Simple Query Example

Create a file `test.py`:

```python
from graphrag import GraphRAG

# Initialize
rag = GraphRAG()

# Ingest a text file
rag.ingest_file("document.txt")

# Query
answer = rag.ask("What is this document about?")
print(answer)
```

Run it:
```bash
python test.py
```

### 3. Edit Code in Acode

1. Open Acode app
2. Navigate to your `Graphrag-` folder
3. Edit `.env` file to change settings
4. Edit your Python scripts
5. Save changes
6. Run in Termux with `python your_script.py`

## Simplified Setup (Without Memgraph)

If you don't want to run Memgraph on mobile, you can use GraphRAG in vector-only mode:

1. Comment out Memgraph settings in `.env`:
```bash
# MEMGRAPH_HOST=localhost
# MEMGRAPH_PORT=7687
```

2. Only use vector search features:
```python
from src.graphrag.vector_store import VectorStore
from src.graphrag.llm_client import LLMClient

vector = VectorStore()
llm = LLMClient()

# Use for basic Q&A
```

## Tips for Mobile Use

1. **Battery**: GraphRAG processing uses CPU, keep charger nearby
2. **Storage**: Make sure you have 500MB+ free space
3. **Connection**: Stable WiFi recommended for API calls
4. **Wake Lock**: Use Termux:Wake Lock to prevent sleep during processing
5. **Background**: Use `screen` or `tmux` for long-running tasks

### Install screen in Termux:
```bash
pkg install screen

# Start a screen session
screen -S graphrag

# Detach: Ctrl+A then D
# Reattach: screen -r graphrag
```

## Troubleshooting

### "Module not found" error
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### API key errors
- Double-check your API keys in `.env`
- Make sure there are no spaces or quotes around the keys
- Verify keys are active on the provider websites

### Slow performance
- Use faster models (haiku, gemini-flash)
- Reduce batch size in config
- Process smaller documents

### Memory issues
```bash
# Check available memory
free -h

# Clear Python cache
find . -type d -name __pycache__ -exec rm -r {} +
```

## Cost Estimates (OpenRouter)

Approximate costs for typical usage:

- Small queries (100 tokens): $0.001 - $0.01
- Document processing (1000 pages): $0.10 - $1.00
- Daily light use: $0.05 - $0.25

Actual costs vary by model choice. Check: https://openrouter.ai/models

## Example: Complete Workflow

```bash
# 1. Start Termux
cd ~/Graphrag-

# 2. Edit config in Acode (if needed)
# Open Acode app, navigate to .env

# 3. Create a test script
cat > simple_test.py << 'EOF'
from graphrag import GraphRAG

rag = GraphRAG()
print("GraphRAG initialized!")

# Add some text
rag.ingest_file("README.md")
print("Document ingested!")

# Ask a question
answer = rag.ask("What is GraphRAG?")
print(f"\nAnswer: {answer}")
EOF

# 4. Run it
python simple_test.py
```

## Next Steps

1. Read the main README.md for full API documentation
2. Try the examples in the `examples/` directory
3. Experiment with different models
4. Build your own applications

## Support

- Main README: See README.md for detailed documentation
- Issues: Report bugs on GitHub
- OpenRouter Docs: https://openrouter.ai/docs

---

Happy coding on mobile! 📱🚀
