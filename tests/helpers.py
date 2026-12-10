"""Shared test data."""
from pathlib import Path

from auditor import parser

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def load(name):
    return parser.parse_config((SAMPLES / name).read_text(encoding="utf-8"))
