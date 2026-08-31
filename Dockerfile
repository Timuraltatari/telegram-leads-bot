# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies required for easyocr (e.g., tesseract, if used, but easyocr often has its own binaries)
# If easyocr has issues, you might need to add specific packages here, but usually Python wheels are enough.

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your application code to the container
COPY . .

# Make port 80 available to the world outside this container
# Telegram bots don't typically listen on a port unless it's for webhooks, 
# but if you ever switch to webhooks, you'd expose the port.
# EXPOSE 80

# Run the Telegram bot when the container launches
# Make sure your .env file is handled by Coolify's environment variable injection
CMD ["python", "main.py"]
