FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy only the runtime application; tests and development files stay out of the image.
COPY qualification/ ./qualification/
COPY main.py ./main.py

CMD ["python", "main.py"]
