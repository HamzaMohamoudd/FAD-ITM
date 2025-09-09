# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file from the producer subfolder
COPY producer/requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the producer script from the producer subfolder
COPY producer/producer.py .

# Run producer.py when the container launches
CMD ["python", "producer.py"]
