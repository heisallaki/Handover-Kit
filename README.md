# Handover Kit

A local-first CLI that analyses software projects, identifies setup requirements and documentation gaps, and prepares software handover documentation.

## Tech stack

Python 3.11+, Typer, Rich and pytest.

## Installation

```bash
git clone https://github.com/heisallaki/Handover-Kit.git
cd Handover-Kit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Usage

```bash
handoverkit --help
handoverkit scan
handoverkit scan ./path/to/project
```

The scanner performs static inspection only. It does not execute project code or modify the inspected project. Environment analysis reports variable names and never reads `.env` files or exposes configuration values.

## Project structure

```text
src/handoverkit/
├── analysis/
├── discovery/
├── generation/
├── utils/
├── cli.py
├── models.py
└── scanner.py
tests/
```

## Status

Phase 5: environment analysis.
