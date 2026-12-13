"""__main__ so `python -m vrstudio` works."""

from vrstudio.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
