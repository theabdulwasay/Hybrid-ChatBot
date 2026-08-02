#!/usr/bin/env python3
"""
Lumina CLI — chat with the same hybrid engine that powers the REST API,
directly from the terminal, without needing the web server running.

Usage:
    python cli.py
"""
from __future__ import annotations

import sys

from app.database import SessionLocal, init_db
from app.engine_manager import hybrid_engine, refresh_index
from app.seed import seed_knowledge_base

BOT_NAME = "Lumina"


def main() -> int:
    init_db()
    db = SessionLocal()
    try:
        seed_knowledge_base(db)
        refresh_index(db)
    finally:
        db.close()

    print(f"{BOT_NAME}: Hi! I'm {BOT_NAME}, a hybrid chatbot (rules + retrieval). "
          f"Type 'help' or 'exit' to quit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{BOT_NAME}: Goodbye!")
            return 0

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "/exit", "/quit"):
            print(f"{BOT_NAME}: Goodbye!")
            return 0

        result = hybrid_engine.respond(user_input)
        print(f"{BOT_NAME}: {result.reply}")


if __name__ == "__main__":
    sys.exit(main())
