#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

# Install Playwright Browsers
playwright install chromium
playwright install-deps

# Collect static files (CSS/JS)
python manage.py collectstatic --no-input

# Run database migrations
python manage.py migrate