import os
import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="GitHub Forked Repos Viewer")

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GITHUB_API_BASE = "https://api.github.com"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "dejpanah")


class ForkedRepo(BaseModel):
    name: str
    full_name: str
    description: Optional[str]
    html_url: str
    stars: int
    forks: int
    language: Optional[str]
    updated_at: str
    original_repo: Optional[dict] = None


async def fetch_all_user_repos(username: str) -> List[dict]:
    """Fetch all repositories for a user (including forks) using pagination."""
    repos = []
    page = 1
    per_page = 100
    
    headers = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        while True:
            url = f"{GITHUB_API_BASE}/users/{username}/repos"
            params = {
                "page": page,
                "per_page": per_page,
                "sort": "updated",
                "direction": "desc",
                "type": "all"
            }
            
            response = await client.get(url, headers=headers, params=params)
            
            if response.status_code == 403:
                raise HTTPException(status_code=403, detail="GitHub API rate limit exceeded. Check your token.")
            elif response.status_code == 404:
                raise HTTPException(status_code=404, detail=f"User '{username}' not found")
            elif response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail=f"GitHub API error: {response.text}")
            
            page_repos = response.json()
            if not page_repos:
                break
                
            repos.extend(page_repos)
            page += 1
            
            # Check if there are more pages
            if len(page_repos) < per_page:
                break
    
    return repos


async def fetch_repo_details(owner: str, repo: str) -> dict:
    """Fetch detailed information for a specific repository."""
    headers = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(f"{GITHUB_API_BASE}/repos/{owner}/{repo}", headers=headers)
        if response.status_code == 200:
            return response.json()
        return {}


@app.get("/api/forked-repos", response_model=List[ForkedRepo])
async def get_forked_repos(username: str = Query(default=GITHUB_USERNAME)):
    """Get all forked repositories for a GitHub user."""
    if not GITHUB_TOKEN:
        raise HTTPException(status_code=500, detail="GitHub token not configured")
    
    all_repos = await fetch_all_user_repos(username)
    
    # Filter for forked repositories
    forked_repos = [repo for repo in all_repos if repo.get("fork", False)]
    
    # Enrich with original repo info
    enriched_repos = []
    for repo in forked_repos:
        original = repo.get("parent")
        original_info = None
        if original:
            original_info = {
                "name": original.get("name"),
                "full_name": original.get("full_name"),
                "description": original.get("description"),
                "html_url": original.get("html_url"),
                "stars": original.get("stargazers_count", 0),
            }
        
        enriched_repos.append(ForkedRepo(
            name=repo["name"],
            full_name=repo["full_name"],
            description=repo.get("description"),
            html_url=repo["html_url"],
            stars=repo.get("stargazers_count", 0),
            forks=repo.get("forks_count", 0),
            language=repo.get("language"),
            updated_at=repo.get("updated_at", ""),
            original_repo=original_info
        ))
    
    # Sort by most recently updated
    enriched_repos.sort(key=lambda x: x.updated_at, reverse=True)
    
    return enriched_repos


@app.get("/api/stats")
async def get_stats(username: str = Query(default=GITHUB_USERNAME)):
    """Get summary statistics about forked repositories."""
    if not GITHUB_TOKEN:
        raise HTTPException(status_code=500, detail="GitHub token not configured")
    
    all_repos = await fetch_all_user_repos(username)
    forked_repos = [repo for repo in all_repos if repo.get("fork", False)]
    
    languages = {}
    total_stars = 0
    total_forks = 0
    
    for repo in forked_repos:
        total_stars += repo.get("stargazers_count", 0)
        total_forks += repo.get("forks_count", 0)
        lang = repo.get("language")
        if lang:
            languages[lang] = languages.get(lang, 0) + 1
    
    return {
        "total_forked_repos": len(forked_repos),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "languages": dict(sorted(languages.items(), key=lambda x: x[1], reverse=True)),
        "username": username
    }


# Serve frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")
    
    @app.get("/")
    async def serve_frontend():
        return FileResponse(os.path.join(frontend_path, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)