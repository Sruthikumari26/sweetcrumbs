
FROM python:3.12.16-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create a non-root user
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app

# Run as non-root
USER appuser

EXPOSE 5002

CMD ["python", "app.py"]

