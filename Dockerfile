
# Python base image
FROM python:3.12-slim

# Set working directory inside container
WORKDIR /app

# Copy dependency file
COPY app/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy Flask application
COPY app/ .

# Expose Flask port
EXPOSE 5000

# Start application using Gunicorn
CMD ["gunicorn", "--workers", "2", "--bind", "0.0.0.0:5000", "app:app"]
