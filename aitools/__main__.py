"""Module entrypoint for `python -m aitools`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
