# Nepal Telecom Chatbot

An AI-powered chatbot developed for Nepal Telecom (NTC) to automate customer support and improve user interaction efficiency.

## Features

* Intelligent customer query handling
* Streamlit web interface
* CSV-based data processing
* PostgreSQL database integration
* Embedding and retrieval-based search
* Fast response generation

## Technologies Used

* Python
* Streamlit
* Pandas
* PostgreSQL
* Ollama


## Project Files

* `app.py` → Main chatbot application
* `scraper_1.py` → Data scraping and preprocessing
* `embed.py` → Embedding generation
* `search.py` → Search functionality
* `rag.py` → Retrieval-Augmented Generation logic
* `load_data.py` → Data loading utilities

## Installation

Clone the repository:

```bash
git clone https://github.com/your-username/ntc-chatbot.git
```

Move into the project folder:

```bash
cd ntc-chatbot
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Chatbot

```bash
streamlit run app.py
```

## Notes

* Ollama must be installed separately.
* PostgreSQL setup is required before running database features.

## Future Improvements

* Voice-based chatbot support
* Multi-language support
* Better NLP understanding
* Live Nepal Telecom API integration


