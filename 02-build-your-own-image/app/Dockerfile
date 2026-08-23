# Start from an image that already contains Python
FROM python:3.12-slim

# All following commands run in this directory inside the image
WORKDIR /app

# Install dependencies first, code second — see "layers" in the lesson
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Documents which port the app listens on (the -p flag does the actual publishing)
EXPOSE 5000

# What containers made from this image should run
CMD ["python", "app.py"]
