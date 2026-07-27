# Document QA Chatbot

This project uses Streamlit, ChromaDB, and Mistral to answer questions from a local PDF document.

## Setup

1. Create and activate a Python virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Place your PDF file in this folder and name it `Document.pdf` or set `PDF_PATH`.
4. Create a `.env` file with your Mistral API key:
   ```env
   MISTRAL_API_KEY=your_key_here
   ```
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## Notes

- The first run will build the vector store from the PDF and save it under `chroma_db/`.
- Later runs will reuse the saved embeddings.


## 📁 Production Directory Structure

```text
📁 DocumentLens/
├── 📄 README.md
├── 📄 app.py
├── 📁 config/
│   └── 📄 settings.yaml
├── 📄 requirements.txt
├── 📁 src/
│   ├── 📄 __init__.py
│   └── 📄 config.py
└── 📁 tests/
    ├── 📄 __init__.py
    └── 📄 test_smoke.py
```

## 🧪 Running Automated Tests

To run the automated production test suite, execute:

```bash
pytest tests/  # or python -m unittest discover -s tests
```
