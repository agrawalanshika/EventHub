import argparse
import json
from dataclasses import asdict

import httpx
from sqlalchemy.orm import Session

from app.db import engine
from app.rag.answers import answer
from app.rag.demo import generate
from app.rag.embeddings import verify
from app.rag.pipeline import ingest
from app.rag.retriever import retrieve


def main():
    parser = argparse.ArgumentParser(description="EventHub policy knowledge base")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup", help="Download and verify the pinned MiniLM encoder")
    commands.add_parser("demo", help="Regenerate demonstration PDFs only")
    for name in ("ingest", "search", "ask"):
        command = commands.add_parser(name)
        command.add_argument("--corpus", choices=("demo", "official"), required=True)
        if name != "ingest":
            command.add_argument("question")
        if name == "ask":
            command.add_argument("--use-chat", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "setup":
            verify(download=True)
            print("MiniLM files verified.")
            return
        if args.command == "demo":
            generate()
            print("Generated six demo files in documents/demo.")
            return
        with Session(engine) as db, db.begin():
            if args.command == "ingest":
                result = ingest(db, args.corpus)
            elif args.command == "search":
                result = [asdict(x) for x in retrieve(db, args.question, args.corpus)]
            else:
                result = asdict(
                    answer(db, args.question, args.corpus, use_chat=args.use_chat)
                )
        print(json.dumps(result, indent=2))
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from None
    except httpx.HTTPError:
        raise SystemExit("Download or inference service unavailable.") from None


if __name__ == "__main__":
    main()
