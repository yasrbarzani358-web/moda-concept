#!/usr/bin/env bash
set -e

cd "$HOME/architectural-concept-process"
source "$HOME/.virtualenvs/archbot/bin/activate"

alembic upgrade head
python -m app.main bot

