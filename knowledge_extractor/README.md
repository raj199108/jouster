# 🧠 Knowledge Extractor

A powerful AI-driven text analysis platform that extracts insights, topics, keywords, summaries, and sentiment from text data using advanced language models.

## 🌟 Features

- **🤖 Multi-Model AI Support**: OpenAI GPT and Google Gemini models
- **📊 Comprehensive Analysis**: Topics, keywords, summaries, and sentiment analysis
- **🔍 Advanced Search**: Search by topics, keywords, or content
- **📱 Interactive Dashboard**: Beautiful Streamlit-based web interface
- **🚀 Batch Processing**: Analyze multiple texts simultaneously
- **🐳 Docker Ready**: Complete containerized deployment
- **📈 Scalable Architecture**: FastAPI backend with PostgreSQL database

## 🚀 Quick Start with Docker

### Prerequisites
- Docker and Docker Compose installed
- API keys for OpenAI and/or Google Gemini

### 1. Clone and Setup
```bash
git clone <repository-url>
cd knowledge_extractor
```

### 2. Set Environment Variables

⚠️ **Important**: You must configure your API keys before running the application. Choose one of the options below:

**Option A: Using .env file (Recommended)**
```bash
vim .env
# Create a .env file  with your actual API keys and configuration as mentioned below in Required variables
```

**Option B: Update docker-compose.yml directly**
Edit the `docker-compose.yml` file and replace the placeholder values in the environment section:
```yaml
environment:
  # Replace with your actual API keys
  OPENAI_API_KEY: your-actual-openai-api-key-here
  GCP_CREDS: your-actual-base64-encoded-gcp-credentials
  LOGFIRE_TOKEN: your-actual-logfire-token
```

Required variables:
```bash
# Service Configuration
SERVICE_NAME=text-analyser
ENVIRONMENT=DEV

# Required: Set at least one AI provider
OPENAI_API_KEY=your-openai-api-key-here
GCP_CREDS=your-base64-encoded-google-cloud-credentials

# Database Configuration (uses Docker defaults)
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/knowledge_extractor

# Optional Configuration
LOGFIRE_TOKEN=your-logfire-token
TIMEZONE=Asia/Kolkata
BATCH_SIZE=5
```

### 3. Start the Application
```bash
# Start all services
docker-compose up --build -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Access the Application
- **🌐 Streamlit Dashboard**: http://localhost:8501
- **🔧 FastAPI Backend**: http://localhost:8000
- **📚 API Documentation**: http://localhost:8000/docs

## 📋 Services Overview

| Service | Port | Description |
|---------|------|-------------|
| **Dashboard** | 8501 | Streamlit web interface |
| **API** | 8000 | FastAPI backend server |
| **Database** | 5432 | PostgreSQL database |

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit     │    │    FastAPI      │    │   PostgreSQL    │
│   Dashboard     │◄──►│    Backend      │◄──►│   Database      │
│   (Port 8501)   │    │   (Port 8000)   │    │   (Port 5432)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
    ┌─────────┐            ┌─────────────┐         ┌─────────────┐
    │  User   │            │ AI Models   │         │ Alembic     │
    │Interface│            │OpenAI/Gemini│         │Migrations   │
    └─────────┘            └─────────────┘         └─────────────┘
```

## 📁 Project Structure

```
knowledge_extractor/
├── 📱 Frontend & UI
│   ├── streamlit_dashboard.py      # Main Streamlit dashboard
│   └── run_dashboard.py           # Dashboard runner script
│
├── 🔧 Backend API
│   ├── app.py                     # FastAPI application entry point
│   ├── routes/
│   │   └── dashboard.py           # API routes for dashboard
│   └── views/
│       └── dashboard_views.py     # Business logic for API endpoints
│
├── 🧠 Core Logic
│   └── core/
│       └── text_analyser.py      # Text analysis and keyword extraction
│
├── 📊 Data Models
│   └── models/
│       ├── db_models.py           # SQLAlchemy database models
│       ├── dashboard_models.py    # Pydantic API models
│       └── llm_models.py         # LLM response models
│
├── 🛠️ Utilities
│   └── utils/
│       ├── db_utils.py           # Database operations
│       ├── llm_utils.py          # LLM integration utilities
│       └── prompt_utils.py       # Prompt management
│
├── ⚙️ Configuration
│   └── configuration/
│       ├── config.py             # Application configuration
│       └── prompts.py            # AI prompts and templates
│
├── 🗄️ Database
│   ├── alembic/                  # Database migrations
│   │   └── versions/
│   │       └── 001_initial_with_keywords.py
│   ├── alembic.ini              # Alembic configuration
│   └── init.sql                 # Database initialization
│
├── 🐳 Deployment
│   ├── docker-compose.yml       # Multi-service Docker setup
│   ├── Dockerfile              # Container definition
│   └── requirements.txt        # Python dependencies
│
└── 📚 Documentation
    ├── README.md               # This file
    ├── POSTMAN_EXAMPLES.md     # API usage examples
    └── STREAMLIT_SETUP.md      # Streamlit configuration guide
```

## 🔧 Core Components

### 1. Text Analyzer (`core/text_analyser.py`)
- **Purpose**: Core text analysis engine
- **Features**:
  - LLM-based metadata extraction (topics, summary, sentiment)
  - NLTK-based keyword extraction using POS tagging
  - Concurrent processing for performance
- **Models Supported**: OpenAI GPT, Google Gemini

### 2. Database Layer (`utils/db_utils.py`)
- **Purpose**: Database operations and management
- **Features**:
  - Async SQLAlchemy operations
  - CRUD operations for text analysis records
  - Search functionality (topic/keyword based)
  - Pagination support

### 3. API Layer (`routes/dashboard.py` + `views/dashboard_views.py`)
- **Purpose**: RESTful API for text analysis operations
- **Endpoints**:
  - `POST /apis/v1/dashboard/analyze` - Analyze texts
  - `GET /apis/v1/dashboard/search` - Search analyses
  - `GET /apis/v1/dashboard/all` - Browse all analyses

### 4. Dashboard (`streamlit_dashboard.py`)
- **Purpose**: Interactive web interface
- **Features**:
  - Multi-text analysis interface
  - Real-time results display
  - Search and browse functionality
  - Responsive design with tabs and expandable sections

## 🗄️ Database Schema

### Text Analysis Table
```sql
CREATE TABLE text_analysis (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(500) NOT NULL,
    input_text TEXT NOT NULL,
    topics JSON,              -- Extracted topics
    keywords JSON,            -- Extracted keywords
    summary TEXT,             -- Generated summary
    sentiment VARCHAR(50),    -- Sentiment classification
    sentiment_score FLOAT,    -- Confidence score
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## 🤖 AI Integration

### Supported Models

#### OpenAI Models
- `gpt-4o-mini` (default)
- `gpt-4o`
- `gpt-5`
- `gpt-4.1`
- `gpt-4.1-mini`
- `o4-mini`

#### Google Gemini Models
- `gemini-2.5-flash` (default)
- `gemini-2.5-pro`

### Analysis Pipeline
1. **Text Input** → Multiple texts via dashboard
2. **LLM Processing** → Extract topics, summary, sentiment
3. **Keyword Extraction** → NLTK-based noun extraction
4. **Database Storage** → Structured data storage
5. **Results Display** → Interactive dashboard presentation

## 🔍 Usage Examples

### Analyze Text via Dashboard
1. Navigate to http://localhost:8501
2. Select AI provider and model
3. Enter text(s) to analyze
4. Click "🚀 Start Analysis"
5. View detailed results with topics, keywords, summary, and sentiment

### Search Previous Analyses
1. Go to "Search & Browse" tab
2. Enter topic or keyword search terms
3. Browse paginated results
4. View detailed analysis in expandable sections

### API Usage
```bash
# Analyze text
curl -X POST "http://localhost:8000/apis/v1/dashboard/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "text": ["Your text to analyze here"],
    "provider": "openai",
    "model": "gpt-4o-mini"
  }'

# Search analyses
curl "http://localhost:8000/apis/v1/dashboard/search?topic=technology&keyword=AI"

# Browse all analyses
curl "http://localhost:8000/apis/v1/dashboard/all?limit=10&offset=0"
```

## 📊 Monitoring and Logging

### Health Checks
- **API**: `GET http://localhost:8000/` 
- **Dashboard**: `GET http://localhost:8501/_stcore/health`
- **Database**: `pg_isready` command

### Logs
```bash
# View all logs
docker-compose logs -f

# Service-specific logs
docker-compose logs -f api
docker-compose logs -f dashboard
docker-compose logs -f postgres
```

### Reset Everything
```bash
# Stop and remove all containers, networks, and volumes
docker-compose down -v

# Remove images (optional)
docker-compose down --rmi all

# Start fresh
docker-compose up --build -d
```

