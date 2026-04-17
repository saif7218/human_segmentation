FROM python:3.11-slim

WORKDIR /app

# Install only essential system dependencies
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libgl1 \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
RUN pip install --no-cache-dir \
    flask==2.2.5 \
    Pillow==9.5.0 \
    numpy==1.26.4 \
    "rembg[cpu]"

# PRE-DOWNLOAD the U^2-Net model during build
RUN python -c "from rembg import remove; from PIL import Image; img = Image.new('RGB', (100, 100), color='white'); remove(img)"

# Copy application
COPY . .

# Create directories
RUN mkdir -p static/uploads static/results

ENV PYTHONUNBUFFERED=1
ENV ORT_PROVIDERS=CPUExecutionProvider

EXPOSE 5000
CMD ["python", "-u", "app.py"]
