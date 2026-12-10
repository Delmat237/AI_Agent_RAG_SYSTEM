# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Set environment variables
ENV FLASK_APP=chat_ui/app.py
ENV FLASK_RUN_HOST=0.0.0.0
ENV HOST=0.0.0.0
ENV PORT=5000
ENV FLASK_DEBUG=0

# Expose the port the app runs on
EXPOSE 5000

# Run the application
CMD ["python", "chat_ui/app.py"]
