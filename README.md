# GitHub Forked Repositories Viewer

A web app to view and explore all forked repositories for a GitHub user.

## Features

- 📋 Lists all forked repositories with name, description, stars, forks, language
- 🔍 Search by repository name or description
- 🎯 Filter by programming language
- 📊 Sort by recently updated, stars, or name
- 📈 Summary statistics (total forks, stars, languages)
- 🔗 Links to original repositories
- 🎨 Clean, responsive GitHub-inspired dark theme

## Quick Start

### 1. Create a GitHub Personal Access Token

1. Go to [GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)](https://github.com/settings/tokens)
2. Click "Generate new token (classic)"
3. Give it a name (e.g., "Forked Repos Viewer")
4. Select **`repo`** scope (full control of private repositories)
5. Click "Generate token"
6. **Copy the token immediately** - you won't see it again!

### 2. Configure Environment

```bash
cd backend
cp .env.example .env
```

Edit `.env` and add your token:
```env
GITHUB_TOKEN=ghp_your_token_here
GITHUB_USERNAME=dejpanah
```

### 3. Install Dependencies & Run

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the server
python main.py
```

The app will be available at **http://localhost:8000**

## Project Structure

```
github-forked-repos/
├── backend/
│   ├── main.py           # FastAPI application
│   ├── requirements.txt  # Python dependencies
│   └── .env.example      # Environment template
└── frontend/
    └── index.html        # Single-page application
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/forked-repos?username=dejpanah` | List all forked repos |
| `GET /api/stats?username=dejpanah` | Get summary statistics |

## Deployment

### Option 1: Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ ./backend
COPY frontend/ ./frontend
EXPOSE 8000
CMD ["python", "backend/main.py"]
```

### Option 2: Deploy to WorkBuddy Cloud

Use the "发布为应用" skill to deploy directly from WorkBuddy.

## Rate Limits

- **With token**: 5,000 requests/hour
- **Without token**: 60 requests/hour (not recommended)

## License

MIT