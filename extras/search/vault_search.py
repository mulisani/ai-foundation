#!/usr/bin/env python3
"""Search the vault: BM25 keyword ranking, optionally re-ranked by embeddings.

Without a model server (or with --no-embed) only the keyword ranking is used.
Re-ranking reorders keyword hits; it cannot find a file that shares no word
with the query.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

WORD = re.compile(r"\w+")
HEADING = re.compile(r"^(?=#{1,3} )", re.MULTILINE)
MAX_CHUNK_CHARS = 3000
CANDIDATES = 20
BM25_K1 = 1.5
BM25_B = 0.75
RANK_FUSION_K = 60
LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")


@dataclass(frozen=True)
class Chunk:
    path: str
    line: int
    text: str


def chunks_of(vault: Path) -> list[Chunk]:
    """Split every Markdown file at its headings, keeping the line numbers."""
    chunks = []
    for path in sorted(vault.rglob("*.md")):
        relative = path.relative_to(vault)
        if any(part.startswith(".") for part in relative.parts):
            continue
        line = 1
        for part in HEADING.split(path.read_text(encoding="utf-8", errors="replace")):
            if part.strip():
                chunks.append(Chunk(relative.as_posix(), line, part[:MAX_CHUNK_CHARS]))
            line += part.count("\n")
    return chunks


def words(text: str) -> list[str]:
    return WORD.findall(text.lower())


def keyword_ranking(chunks: list[Chunk], query: str) -> list[Chunk]:
    """Return the matching chunks, best BM25 score first."""
    counts = [Counter(words(f"{chunk.path} {chunk.text}")) for chunk in chunks]
    if not counts:
        return []
    average = sum(sum(c.values()) for c in counts) / len(counts)
    scores = [0.0] * len(chunks)
    for term in set(words(query)):
        containing = sum(1 for c in counts if term in c)
        if not containing:
            continue
        rarity = math.log(1 + (len(counts) - containing + 0.5) / (containing + 0.5))
        for index, count in enumerate(counts):
            frequency = count[term]
            if frequency:
                length = 1 - BM25_B + BM25_B * sum(count.values()) / average
                scores[index] += rarity * frequency * (BM25_K1 + 1) / (
                    frequency + BM25_K1 * length)
    order = sorted((i for i, s in enumerate(scores) if s > 0), key=lambda i: -scores[i])
    return [chunks[i] for i in order]


def embed(url: str, model: str, texts: list[str]) -> list[list[float]]:
    """Call an Ollama-style embedding endpoint."""
    body = json.dumps({"model": model, "input": texts}).encode("utf-8")
    request = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        vectors = json.load(response)["embeddings"]
    if len(vectors) != len(texts):
        raise ValueError("the server returned the wrong number of embeddings")
    return vectors


def cosine(a: list[float], b: list[float]) -> float:
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / norm if norm else 0.0


def rerank(candidates: list[Chunk], query: str, url: str, model: str) -> list[Chunk]:
    """Fuse the keyword rank and the embedding rank (reciprocal rank fusion)."""
    vectors = embed(url, model, [query] + [chunk.text for chunk in candidates])
    similarity = [cosine(vectors[0], vector) for vector in vectors[1:]]
    by_meaning = sorted(range(len(candidates)), key=lambda i: -similarity[i])
    meaning_rank = {index: rank for rank, index in enumerate(by_meaning)}
    fused = sorted(
        range(len(candidates)),
        key=lambda i: -(1 / (RANK_FUSION_K + i) + 1 / (RANK_FUSION_K + meaning_rank[i])))
    return [candidates[i] for i in fused]


def snippet(chunk: Chunk, query: str) -> str:
    terms = set(words(query))
    lines = [line.strip() for line in chunk.text.splitlines() if line.strip()]
    match = next((line for line in lines if terms & set(words(line))), lines[0])
    return match[:160]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("query")
    parser.add_argument("--vault", default=os.environ.get("VAULT_PATH"),
                        help="vault root (default: $VAULT_PATH)")
    parser.add_argument("-k", type=int, default=5, help="number of results")
    parser.add_argument("--no-embed", action="store_true", help="keyword search only")
    parser.add_argument("--model", default=os.environ.get("EMBED_MODEL", "bge-m3"))
    parser.add_argument("--url", default=os.environ.get(
        "EMBED_URL", "http://localhost:11434/api/embed"))
    parser.add_argument("--allow-remote", action="store_true",
                        help="allow sending vault text to a server on another machine")
    args = parser.parse_args(argv)
    if not args.vault or not Path(args.vault).expanduser().is_dir():
        parser.error("give --vault (or set VAULT_PATH) pointing to a directory")
    if args.k < 1:
        parser.error("-k must be at least 1")
    local = urllib.parse.urlsplit(args.url).hostname in LOCAL_HOSTS
    if not (args.no_embed or local or args.allow_remote):
        parser.error("--url is not on this machine; add --allow-remote to send text there")

    try:
        hits = keyword_ranking(chunks_of(Path(args.vault).expanduser()), args.query)
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    hits = hits[:max(CANDIDATES, args.k)]
    if hits and not args.no_embed:
        try:
            hits = rerank(hits, args.query, args.url, args.model)
        except (urllib.error.URLError, OSError, ValueError, KeyError, TypeError) as error:
            print(f"note: no embeddings ({error}); keyword ranking only", file=sys.stderr)

    if not hits:
        print("no matches (this does not prove absence; try other words)")
    for chunk in hits[:args.k]:
        print(f"{chunk.path}:{chunk.line}: {snippet(chunk, args.query)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
