# Nova Shield

Nova Shield is an enterprise-grade AI moderation and anti-scam platform for Discord, designed for communities with 100k+ members. It utilizes a modular "Shield" architecture to detect and mitigate threats in real-time.

## Features

- **AI Spam Detection**: Entropy analysis, velocity tracking, and fuzzy duplicate detection.
- **Raid Protection**: Join-burst heuristics and account age scoring.
- **Scam & Phishing Detection**: Homoglyph detection, crypto-wallet pattern matching, and malicious domain analysis.
- **Impersonation Detection**: Semantic similarity checks for high-profile figures and server staff.
- **Structured Logging**: JSON-ready logs via `structlog` for SIEM integration.
- **Async-Safe Database**: Persistent auditing and incident tracking via SQLAlchemy/PostgreSQL.

## Architecture

```text
nova_shield/
├── core/             # Bot bootstrap and configuration
├── database/         # SQLAlchemy models and async session management
├── engines/          # Specialized detection modules (The Shield)
├── cogs/             # Discord event listeners and slash commands
├── utils/            # Shared actions and embed templates
└── main.py           # Entry point
```

## Setup & Deployment

### 1. Prerequisites
- Python 3.11+
- PostgreSQL (recommended) or SQLite
- Discord Bot Token with `Message Content` and `Server Members` intents.

### 2. Installation
```bash
git clone <repo-url>
cd nova-shield
pip install -r requirements.txt
```

### 3. Configuration
Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
```

### 4. Running
```bash
python main.py
```

### Docker Deployment
```bash
docker-compose up -d
```

## Security Hardening
- **Hierarchy Awareness**: The bot will never attempt to moderate users with a higher or equal role.
- **Permission Validation**: All slash commands are protected by specific Discord permissions (Administrator, Ban Members, etc.).
- **Rate Limiting**: Detection engines include internal cooldowns to prevent API abuse.

## Future Expansion
- **OpenAI Integration**: For advanced semantic analysis of message context.
- **Perspective API**: For toxic speech and harassment detection.
- **Redis Caching**: To scale velocity checks across multiple bot shards.
