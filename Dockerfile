# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set environment variables to prevent interactive prompts during installation
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies, including Firefox ESR (Extended Support Release)
RUN apt-get update && apt-get install -y \
    firefox-esr \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Download and install geckodriver for the correct architecture
ARG TARGETARCH
RUN GECKODRIVER_VERSION="v0.34.0" && \
    ARCH=${TARGETARCH:-"amd64"} && \
    if [ "$ARCH" = "amd64" ]; then GECKO_ARCH="linux64"; elif [ "$ARCH" = "arm64" ]; then GECKO_ARCH="linux-aarch64"; fi && \
    wget --no-verbose -O /tmp/geckodriver.tar.gz "https://github.com/mozilla/geckodriver/releases/download/${GECKODRIVER_VERSION}/geckodriver-${GECKODRIVER_VERSION}-${GECKO_ARCH}.tar.gz" && \
    tar -C /usr/local/bin -zxf /tmp/geckodriver.tar.gz && \
    rm /tmp/geckodriver.tar.gz

# Set the working directory inside the container
WORKDIR /app

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application's code
COPY . .

# Define the command to run your app
CMD ["python", "-u", "scraper.py"]