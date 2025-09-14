#!/usr/bin/env bash
set -euo pipefail

if [ ! -f .env ]; then
  echo ".env not found. Copying from .env.example..."
  cp .env.example .env
  echo "Please edit .env with valid credentials and URLs."
  exit 1
fi

python -m src.app.cli scrape
