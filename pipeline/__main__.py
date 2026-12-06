"""Extract one PDF and print the result as JSON.

    api/.venv/bin/python -m pipeline path/to/report.pdf
"""
import sys

from .pdf_extract import extract_pdf

if len(sys.argv) != 2:
    sys.exit("usage: python -m pipeline report.pdf")
print(extract_pdf(sys.argv[1]).model_dump_json(indent=2, exclude={"results": {"__all__": {"source": {"bbox"}}}}))
