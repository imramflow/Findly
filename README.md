<div align="center">
  <h1>Findly</h1>
  <p><strong>AI-Powered Website Analysis Platform</strong></p>
  <p>
    <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+">
    <img src="https://img.shields.io/badge/react-18.x-61DAFB" alt="React 18">
    <img src="https://img.shields.io/badge/flask-3.x-black" alt="Flask">
    <img src="https://img.shields.io/github/license/imramflow/Findly" alt="MIT License">
  </p>
  <p>Analyze any website for <strong>SEO</strong>, <strong>performance</strong>, <strong>technology stack</strong>, and <strong>content quality</strong> — all from your terminal.</p>
</div>

---

## Features

- **SEO Analysis** — Meta tags, headings, HTTPS, canonical URLs, Open Graph, Twitter Cards, structured data, keyword extraction, and actionable recommendations
- **Performance Analysis** — Page size, compression (gzip/brotli), render-blocking resources, request counting, image optimization, and Core Web Vitals estimation
- **Technology Detection** — CMS, frameworks, JS libraries, analytics tools, CDNs, server headers, and hosting provider via 80+ regex patterns + DNS lookup
- **Content Analysis** — Word count, sentiment analysis (TextBlob NLP), n-gram keyword extraction (bigrams/trigrams), Flesch readability scoring, content-to-HTML ratio, and topic detection
- **PDF Reports** — Export professional PDF reports for any analysis
- **Modern UI** — Dark theme, glassmorphism, animated transitions, responsive design (mobile + desktop)
- **Multi-language** — English, French, Arabic

## Quick Start

### One-command launch

```bash
findly
```

If you haven't set it up yet, install the CLI launcher:

```bash
# Clone the repo
git clone https://github.com/imramflow/Findly.git
cd Findly

# Set up the backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set up the frontend
cd frontend && npm install && cd ..

# Install the 'findly' command
chmod +x ~/.local/bin/findly 2>/dev/null || cp scripts/findly.sh ~/.local/bin/findly && chmod +x ~/.local/bin/findly
```

Then type `findly` anywhere to launch both backend and frontend.

### Manual launch

```bash
# Terminal 1: Backend
source venv/bin/activate
python -m flask run

# Terminal 2: Frontend
cd frontend
npm start
```

Visit **http://localhost:3000**

### Docker

```bash
cp .env.example .env
docker-compose up -d
docker-compose exec flask python scripts/init_db.py
```

Visit **http://localhost:5000**

## How It Works

1. Enter a URL in the search bar
2. Findly crawls the site and runs 4 parallel analyzers:
   - **SEO Analyzer** — inspects HTML structure, meta tags, headers, links
   - **Performance Analyzer** — measures page weight, compression, resources
   - **Technology Detector** — identifies the tech stack via patterns + headers + DNS
   - **Content Analyzer** — processes text with NLP for sentiment, readability, keywords
3. Results are scored (0–100) per category with a weighted overall score
4. View detailed results or download a PDF report

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/analyze` | Start a new analysis |
| `GET` | `/api/analysis/<id>` | Get analysis results |
| `GET` | `/api/analyses` | List all analyses |
| `DELETE` | `/api/analysis/<id>` | Delete an analysis |
| `GET` | `/api/analysis/<id>/report` | Download PDF report |
| `GET` | `/health` | Health check |
| `GET` | `/api/status` | Application status |

## Configuration

Copy `.env.example` to `.env` and configure:

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `development` | Environment mode |
| `DATABASE_URL` | `sqlite:///app.db` | Database connection |
| `REDIS_URL` | `redis://localhost:6379` | Redis (optional, for Celery) |
| `GOOGLE_PAGESPEED_API_KEY` | — | Google PageSpeed API key |
| `WAPPALYZER_API_KEY` | — | Wappalyzer API key |

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python, Flask, SQLAlchemy |
| **Frontend** | React, Framer Motion, react-i18next |
| **Analysis** | BeautifulSoup, Selenium, TextBlob, DNS resolver |
| **Database** | SQLite (dev), PostgreSQL (production) |
| **Task Queue** | Celery + Redis (optional) |
| **Container** | Docker, docker-compose |

## Project Structure

```
Findly/
├── backend/
│   ├── api/            # REST API routes
│   ├── services/       # Analyzers (SEO, perf, tech, content)
│   ├── models/         # Database models
│   ├── generators/     # PDF report generator
│   └── tasks/          # Celery tasks
├── frontend/
│   ├── src/
│   │   ├── components/ # UI components
│   │   ├── pages/      # Page views
│   │   └── i18n/       # Translations (EN, FR, AR)
│   └── public/
├── scripts/            # Utility scripts
└── tests/              # Test suite
```

## Development

```bash
# Install dev dependencies
pip install -r requirements.txt

# Run tests
pytest

# Run with coverage
pytest --cov=backend

# Build frontend
cd frontend && npm run build
```

## License

[MIT](LICENSE) — feel free to use, modify, and distribute.
