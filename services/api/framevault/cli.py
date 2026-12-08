"""Admin CLI. Creates users when self-service sign-up is turned off (FV_REGISTRATION_ENABLED=false, D-020).

Usage:
    python -m framevault.cli create-user --email you@example.com --name "Your Name"
    python -m framevault.cli worker [--once]
The password is read interactively (or from FV_NEW_USER_PASSWORD for scripts).
"""

from __future__ import annotations

import argparse
import getpass
import os
import sys

from framevault.db import get_sessionmaker, import_all_models
from framevault.identity.service import create_user_with_workspace


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="framevault")
    sub = parser.add_subparsers(dest="cmd", required=True)
    cu = sub.add_parser("create-user")
    cu.add_argument("--email", required=True)
    cu.add_argument("--name", required=True)
    wk = sub.add_parser("worker", help="run the background job worker")
    wk.add_argument("--once", action="store_true", help="process at most one job, then exit")
    args = parser.parse_args(argv)

    import_all_models()
    if args.cmd == "create-user":
        password = os.environ.get("FV_NEW_USER_PASSWORD") or getpass.getpass("Password (min 12 chars): ")
        with get_sessionmaker()() as db:
            try:
                user, ws = create_user_with_workspace(db, email=args.email, password=password,
                                                      display_name=args.name)
            except ValueError as e:
                print(f"error: {e}", file=sys.stderr)
                return 2
        print(f"created user {user.id} with workspace {ws.id}")
    elif args.cmd == "worker":
        from framevault.core.logging import configure_logging
        from framevault.jobs.worker import run_forever, run_once

        configure_logging()
        if args.once:
            job = run_once()
            print(f"processed job {job.id}" if job else "no job ready")
        else:
            try:
                run_forever()
            except KeyboardInterrupt:
                pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
