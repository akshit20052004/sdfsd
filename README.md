# Corporate Agent - RAG Application

A Retrieval-Augmented Generation (RAG) application built with LangChain and Streamlit that helps review and validate legal documents for business incorporation within the Abu Dhabi Global Market (ADGM) jurisdiction.

## Features

- 📄 Upload and process `.docx` and `.pdf` documents
- 🔍 Semantic search using FAISS vector store
- 🤖 AI-powered document review using Google Gemini
- 📊 Support for multiple data sources (local files and URLs)

## Tech Stack

- **Framework**: Streamlit
- **LLM**: Google Gemini (gemini-2.0-flash)
- **Embeddings**: HuggingFace BGE (default) or Google Gemini Embeddings
- **Vector Store**: FAISS
- **Document Processing**: LangChain, Unstructured

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/corporate-agent.git
   cd corporate-agent
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your actual API keys
   ```

## Configuration

Create a `.env` file with the following variables:

| Variable | Description |
|----------|-------------|
| `Google_api_key` | Your Google Gemini API key |
| `google_programmable_search_engine` | Your Google Programmable Search Engine key |
| `USE_GOOGLE_EMB` | Set to `1` to use Google embeddings instead of local HuggingFace |

## Usage

Run the Streamlit application:

```bash
streamlit run main.py
```

Then:
1. Upload a `.docx` or `.pdf` document
2. Enter your query about the document
3. Click "SUBMIT" to get AI-powered analysis

## Project Structure

```
├── main.py                 # Streamlit application entry point
├── langchain_helper.py     # LangChain utilities and RAG logic
├── knowledge_base/         # Directory for reference documents
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
