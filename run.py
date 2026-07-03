#!/usr/bin/env python3
"""
FastAPI server to serve the Tamil Baptist Catechism website
"""

import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

app = FastAPI(title="Tamil Baptist Catechism")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Render the catechism page from data/questions.json"""
    data_file = Path("data/questions.json")
    questions = json.loads(data_file.read_text(encoding="utf-8"))
    return templates.TemplateResponse(
        "index.html", {"request": request, "questions": questions}
    )


if __name__ == "__main__":
    import uvicorn
    print("Starting Tamil Baptist Catechism server...")
    print("Open your browser at: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
