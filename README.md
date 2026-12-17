# GeoGuide AI Agent

GeoGuide AI is an AI-powered geographical information and navigation agent that helps users explore locations, discover nearby places, and access useful geographical information through natural-language conversations.

The project initially focuses on Uganda, starting with Kampala, with plans for broader geographical coverage.

## Features

- **AI Conversations:** Natural-language interaction powered by Groq.
- **RAG:** Retrieves relevant information from a geographical knowledge base using ChromaDB.
- **Geocoding:** Converts place names into geographical coordinates using OpenStreetMap Nominatim.
- **Nearby Place Discovery:** Finds restaurants, hospitals, pharmacies, hotels, universities and other nearby establishments using the Overpass API.
- **Navigation:** Route calculation and directions planned.

## Technology Stack

- Python
- Groq API (`openai/gpt-oss-120b`)
- Sentence Transformers
- ChromaDB
- OpenStreetMap (Nominatim and Overpass API)
- FastAPI and React (planned)

## Project Structure

```text
geoguide-ai-agent/
├── src/
│   ├── agent/
│   ├── rag/
│   ├── memory/
│   ├── tools/
│   ├── utils/
│   ├── main.py
│   └── config.py
├── data/
│   ├── documents/
│   └── processed/
├── tests/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

**1. Clone the repository**

```bash
git clone https://github.com/StaceyAmpaire/geoguide-ai-agent.git
cd geoguide-ai-agent
```

**2. Create and activate a virtual environment**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Create a `.env` file and add your Groq API key:

```env
GROQ_API_KEY=your_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

**5. Run the application**

```bash
python -m src.main
```

## Development Status

The project currently includes the foundational AI integration, RAG-based knowledge retrieval, geocoding, and nearby-place discovery. Routing, persistent memory, agent orchestration, and the web interface are under development.

## Author

**Stacey Ampaire**

[GitHub](https://github.com/StaceyAmpaire)