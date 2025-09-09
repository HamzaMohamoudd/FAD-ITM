# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file from the detection_api subfolder
COPY detection_api/requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy all the application files from the detection_api subfolder
COPY detection_api/main.py .
COPY detection_api/detector.py .
COPY detection_api/features.py .
COPY detection_api/config.py .

# Copy the models directory from the project root
COPY models ./models

# Run main.py when the container launches
CMD ["python", "main.py"]
