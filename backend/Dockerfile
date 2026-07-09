FROM python:3.12-slim

# tesseract-ocr + poppler are native deps required by pytesseract/pdfplumber —
# these do NOT come from pip and are the most common "works on my machine but
# not in the container" gap for this kind of OCR project.
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    libtesseract-dev \
    poppler-utils \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Non-root user: running as root in a container is a needless privilege
# escalation surface if the container is ever compromised.
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
