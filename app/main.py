from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
INDEX_FILE = STATIC_DIR / "index.html"

app = FastAPI(title="Social Metrics Aggregator", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def _load_index() -> str:
    if not INDEX_FILE.exists():
        raise RuntimeError("Missing index.html in static directory")
    return INDEX_FILE.read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse)
def root_page() -> str:
    return _load_index()


class MetricsRequest(BaseModel):
    urls: List[str] = Field(..., min_items=1, description="List of TikTok, YouTube, YouTube Shorts, or Instagram URLs")


class MetricResponse(BaseModel):
    url: str
    platform: Optional[str]
    title: Optional[str]
    uploader: Optional[str]
    view_count: Optional[int]
    comment_count: Optional[int]
    repost_count: Optional[int]
    like_count: Optional[int]


class MetricsResponse(BaseModel):
    results: List[MetricResponse]
    failed: Dict[str, str]


YDL_OPTIONS: Dict[str, Any] = {
    "skip_download": True,
    "quiet": True,
    "nocheckcertificate": True,
    "no_warnings": True,
    "ignoreerrors": False,
}


def extract_metrics(url: str) -> MetricResponse:
    try:
        with YoutubeDL(YDL_OPTIONS) as ydl:
            info = ydl.extract_info(url, download=False)
    except DownloadError as exc:
        raise ValueError(str(exc)) from exc

    def _first_available(*keys: str) -> Optional[int]:
        for key in keys:
            value = info.get(key)
            if isinstance(value, int):
                return value
        return None

    return MetricResponse(
        url=url,
        platform=info.get("extractor_key"),
        title=info.get("title"),
        uploader=info.get("uploader"),
        view_count=_first_available("view_count", "play_count"),
        comment_count=_first_available("comment_count"),
        repost_count=_first_available("repost_count", "repost_count_estimated", "share_count"),
        like_count=_first_available("like_count"),
    )


@app.post("/api/metrics", response_model=MetricsResponse)
def api_metrics(payload: MetricsRequest) -> MetricsResponse:
    unique_urls: List[str] = []
    for url in payload.urls:
        normalized = url.strip()
        if not normalized:
            continue
        if normalized not in unique_urls:
            unique_urls.append(normalized)

    if not unique_urls:
        raise HTTPException(status_code=400, detail="No valid URLs provided")

    results: List[MetricResponse] = []
    failed: Dict[str, str] = {}

    for url in unique_urls:
        try:
            results.append(extract_metrics(url))
        except ValueError as exc:
            failed[url] = str(exc)

    if not results and failed:
        raise HTTPException(status_code=400, detail={"failed": failed})

    return MetricsResponse(results=results, failed=failed)
