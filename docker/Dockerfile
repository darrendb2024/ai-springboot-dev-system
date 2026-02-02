# Multi-stage Dockerfile for AI SpringBoot Development System

FROM python:3.11-slim as base

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    wget \
    openjdk-17-jdk \
    maven \
    && rm -rf /var/lib/apt/lists/*

# Set Java environment variables
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV MAVEN_HOME=/usr/share/maven
ENV PATH="${JAVA_HOME}/bin:${MAVEN_HOME}/bin:${PATH}"

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY config/ ./config/

# Create necessary directories
RUN mkdir -p logs workspace target_projects

# Set Python path
ENV PYTHONPATH=/app

# Expose metrics port (optional)
EXPOSE 9090

# Default command
CMD ["python", "-m", "src.main", "--help"]


# Development stage with additional tools
FROM base as development

# Install development tools
RUN pip install --no-cache-dir \
    ipython \
    jupyter \
    pytest-watch

# Install code quality tools
RUN pip install --no-cache-dir \
    black \
    flake8 \
    mypy

CMD ["/bin/bash"]


# Production stage - minimal image
FROM base as production

# Remove unnecessary files
RUN rm -rf /var/cache/apt/* /tmp/*

# Run as non-root user
RUN useradd -m -u 1000 aidev && \
    chown -R aidev:aidev /app

USER aidev

CMD ["python", "-m", "src.main"]
