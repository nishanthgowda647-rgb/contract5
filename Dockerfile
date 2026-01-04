# 1. Use an official Python runtime that matches your local version
FROM python:3.13-bookworm

# 2. Set environment variables to prevent Python from buffering stdout
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# 3. Set work directory
WORKDIR /app

# 4. Install dependencies
# We copy requirements first to cache this layer
COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install -r requirements.txt

# 5. Install Playwright Browsers AND System Dependencies
# Since we are root in Docker, --with-deps will succeed!
RUN playwright install --with-deps chromium

# 6. Copy the rest of the application code
COPY . /app/

# 7. Collect static files
RUN python manage.py collectstatic --no-input

# 8. Define the command to run your app
# Added --timeout 120 to give Playwright enough time to launch on free servers
CMD ["sh", "-c", "python manage.py migrate && gunicorn core.wsgi:application --bind 0.0.0.0:$PORT --timeout 120"]
