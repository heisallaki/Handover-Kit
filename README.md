# Handover Kit

A CLI tool that generates software project handover documentation and identifies missing setup requirements.

## Tech stack

- Python 3.11+
- Typer
- Rich
- pytest

## Installation

```bash
git clone https://github.com/heisallaki/Handover-Kit.git
cd Handover-Kit
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Usage

```bash
handoverkit --help
handoverkit --version
```

## Project structure

```text
src/handoverkit/   CLI and application modules
tests/             Automated tests
```

## Status

Project foundation in progress. Project discovery and handover generation are planned.
