from dataclasses import dataclass, field
from typing import Literal

@dataclass
class Article:
    id: int
    source_type: Literal["url", "text", "csv"]
    title: str
    text: str
    url: str | None = None
    status: Literal["ok", "error"] = "ok"
    error: str | None = None
    summary: list[str] = field(default_factory=list)
    cluster_id: int | None = None
    topic_actual: str | None = None
    source_name: str | None = None
    published_date: str | None = None
    author: str | None = None
    translator: str | None = None
    license: str | None = None
    license_url: str | None = None

@dataclass
class Cluster:
    id: int
    label: str
    keywords: list[str]
    article_ids: list[int]
