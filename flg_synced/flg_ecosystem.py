#!/usr/bin/env python3
"""Additive FLG knowledge, archive, AI and GitHub integration."""

import argparse
import hashlib
import json
import os
import sqlite3
import sys
import tarfile
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path.home() / "FLG-OS"
DATA = Path.home() / ".flg-ecosystem"
DB = DATA / "knowledge.sqlite3"
ARCHIVES = Path.home() / "FLG-OS-Vault" / "archives"

EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__",
    ".flg_trash", ".cache", "build", ".gradle",
    "site-packages", ".idea",
}

SECRET_NAMES = {
    ".env", ".env.local", ".env.production",
    "id_rsa", "id_ed25519", "credentials.json",
    "secrets.json", "token.json",
}

def ensure():
    DATA.mkdir(parents=True, exist_ok=True)
    ARCHIVES.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS knowledge (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            source TEXT,
            category TEXT,
            created REAL NOT NULL
        )
        """)
        db.execute("""
        CREATE INDEX IF NOT EXISTS knowledge_category
        ON knowledge(category)
        """)
        db.execute("""
        CREATE TABLE IF NOT EXISTS archive_log (
            id TEXT PRIMARY KEY,
            source TEXT NOT NULL,
            archive TEXT NOT NULL,
            manifest TEXT NOT NULL,
            created REAL NOT NULL,
            files INTEGER NOT NULL,
            bytes INTEGER NOT NULL
        )
        """)

def db_connect():
    ensure()
    return sqlite3.connect(DB)

def add_knowledge(title, body, source="", category="general"):
    if not title.strip() or not body.strip():
        raise ValueError("Title and body are required.")
    item_id = uuid.uuid4().hex
    with db_connect() as db:
        db.execute("""
        INSERT INTO knowledge
        (id,title,body,source,category,created)
        VALUES (?,?,?,?,?,?)
        """, (item_id, title, body, source, category, time.time()))
    return item_id

def search_knowledge(query, limit=10):
    limit = max(1, min(int(limit), 50))
    words = [x.strip().lower() for x in query.split() if x.strip()]
    if not words:
        return []
    with db_connect() as db:
        rows = db.execute("""
        SELECT id,title,body,source,category,created
        FROM knowledge ORDER BY created DESC
        """).fetchall()
    found = []
    for row in rows:
        haystack = (row[1] + "\n" + row[2] + "\n" +
                    (row[3] or "") + "\n" + (row[4] or "")).lower()
        if all(word in haystack for word in words):
            found.append({
                "id": row[0], "title": row[1],
                "body": row[2][:4000], "source": row[3],
                "category": row[4], "created": row[5],
            })
        if len(found) >= limit:
            break
    return found

def safe_source(path):
    p = Path(path).expanduser().resolve()
    if not p.exists():
        raise FileNotFoundError(p)
    if p == Path.home() or p == ROOT.parent:
        raise ValueError("Refusing to archive a broad home/root directory.")
    return p

def archive_project(path):
    source = safe_source(path)
    archive_id = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]
    target = ARCHIVES / (archive_id + ".tar.gz")
    manifest_path = ARCHIVES / (archive_id + ".manifest.json")
    records = []
    total_bytes = 0

    def include_file(p):
        if p.name in SECRET_NAMES:
            return False
        if p.name.startswith(".env."):
            return False
        if any(part in EXCLUDED_DIRS for part in p.parts):
            return False
        if p.is_symlink():
            return False
        return p.is_file()

    with tarfile.open(target, "w:gz") as tar:
        files = [source] if source.is_file() else sorted(source.rglob("*"))
        for p in files:
            if not include_file(p):
                continue
            try:
                relative = p.relative_to(source.parent)
                size = p.stat().st_size
                digest = hashlib.sha256(p.read_bytes()).hexdigest()
                tar.add(p, arcname=str(relative), recursive=False)
                records.append({
                    "path": str(relative),
                    "size": size,
                    "sha256": digest,
                })
                total_bytes += size
            except (OSError, ValueError) as exc:
                records.append({"path": str(p), "error": str(exc)})

    manifest = {
        "id": archive_id,
        "source": str(source),
        "created": time.time(),
        "archive": str(target),
        "file_count": len(records),
        "source_bytes": total_bytes,
        "files": records,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2))
    with db_connect() as db:
        db.execute("""
        INSERT INTO archive_log
        (id,source,archive,manifest,created,files,bytes)
        VALUES (?,?,?,?,?,?,?)
        """, (archive_id, str(source), str(target),
              str(manifest_path), time.time(), len(records), total_bytes))
    return manifest

def archive_list():
    with db_connect() as db:
        rows = db.execute("""
        SELECT id,source,archive,created,files,bytes
        FROM archive_log ORDER BY created DESC LIMIT 100
        """).fetchall()
    return [
        {"id": r[0], "source": r[1], "archive": r[2],
         "created": r[3], "files": r[4], "bytes": r[5]}
        for r in rows
    ]

def http_json(url, payload=None, headers=None, timeout=45):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=headers or {})
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read(4 * 1024 * 1024).decode())

def ask_ollama(prompt, model):
    host = os.environ.get("FLG_OLLAMA_URL", "http://127.0.0.1:11434")
    return http_json(
        host.rstrip("/") + "/api/chat",
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "stream": False},
    )

def ask_openai_compatible(prompt, model):
    endpoint = os.environ.get("FLG_AI_BASE_URL", "").rstrip("/")
    key = os.environ.get("FLG_AI_API_KEY", "")
    if not endpoint or not key:
        raise RuntimeError(
            "Set FLG_AI_BASE_URL and FLG_AI_API_KEY before using this provider."
        )
    return http_json(
        endpoint + "/chat/completions",
        {"model": model, "messages": [{"role": "user", "content": prompt}]},
        {"Authorization": "Bearer " + key},
    )

def github_repositories():
    token = os.environ.get("GITHUB_TOKEN", "")
    username = os.environ.get("GITHUB_USER", "")
    if not username:
        raise RuntimeError("Set GITHUB_USER to your GitHub account name.")
    headers = {"Accept": "application/vnd.github+json",
               "User-Agent": "FLG-OS-Ecosystem"}
    if token:
        headers["Authorization"] = "Bearer " + token
    return http_json(
        "https://api.github.com/users/" + username + "/repos?per_page=100",
        headers=headers,
    )

def run_existing_worker(belt, target, args_json, kwargs_json,
                        workers, ttl, timeout):
    import subprocess
    cli = ROOT / "tools" / "flg-supervisor.py"
    if not cli.is_file():
        raise FileNotFoundError(cli)
    command = [
        sys.executable, str(cli), "run",
        "--belt", belt, "--target", target,
        "--args", args_json, "--kwargs", kwargs_json,
        "--workers", str(workers), "--ttl", str(ttl),
        "--timeout", str(timeout),
    ]
    completed = subprocess.run(
        command, cwd=str(ROOT), text=True,
        capture_output=True, timeout=timeout + 30,
    )
    print(completed.stdout)
    if completed.stderr:
        print(completed.stderr, file=sys.stderr)
    return completed.returncode

def main():
    parser = argparse.ArgumentParser(
        description="FLG additive ecosystem tools"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init")

    add = sub.add_parser("knowledge-add")
    add.add_argument("--title", required=True)
    add.add_argument("--body", required=True)
    add.add_argument("--source", default="")
    add.add_argument("--category", default="general")

    search = sub.add_parser("knowledge-search")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)

    arc = sub.add_parser("archive")
    arc.add_argument("path", help="Explicit source file or directory")

    sub.add_parser("archive-list")

    ai = sub.add_parser("ai-ask")
    ai.add_argument("--provider", choices=["ollama", "openai"], required=True)
    ai.add_argument("--model", required=True)
    ai.add_argument("--prompt", required=True)

    sub.add_parser("github-repos")

    worker = sub.add_parser("worker-run")
    worker.add_argument("--belt", required=True)
    worker.add_argument("--target", required=True)
    worker.add_argument("--args", default="[]")
    worker.add_argument("--kwargs", default="{}")
    worker.add_argument("--workers", type=int, default=1)
    worker.add_argument("--ttl", type=int, default=120)
    worker.add_argument("--timeout", type=int, default=3600)

    a = parser.parse_args()

    if a.cmd == "init":
        ensure()
        print(json.dumps({
            "status": "ready", "database": str(DB),
            "archive_directory": str(ARCHIVES),
        }, indent=2))

    elif a.cmd == "knowledge-add":
        print(json.dumps({"id": add_knowledge(
            a.title, a.body, a.source, a.category
        )}, indent=2))

    elif a.cmd == "knowledge-search":
        print(json.dumps(search_knowledge(a.query, a.limit), indent=2))

    elif a.cmd == "archive":
        print(json.dumps(archive_project(a.path), indent=2))

    elif a.cmd == "archive-list":
        print(json.dumps(archive_list(), indent=2))

    elif a.cmd == "ai-ask":
        result = (
            ask_ollama(a.prompt, a.model)
            if a.provider == "ollama"
            else ask_openai_compatible(a.prompt, a.model)
        )
        print(json.dumps(result, indent=2))

    elif a.cmd == "github-repos":
        repos = github_repositories()
        print(json.dumps([
            {"name": r.get("full_name"), "private": r.get("private"),
             "size_kb": r.get("size"), "url": r.get("html_url"),
             "updated": r.get("updated_at")}
            for r in repos
        ], indent=2))

    elif a.cmd == "worker-run":
        code = run_existing_worker(
            a.belt, a.target, a.args, a.kwargs,
            a.workers, a.ttl, a.timeout,
        )
        raise SystemExit(code)

if __name__ == "__main__":
    main()
