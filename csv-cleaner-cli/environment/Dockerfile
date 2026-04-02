FROM python:3.13-slim

WORKDIR /app

# Copy all project files into the container
COPY . /app/

# Ensure scripts are executable
RUN chmod +x solution/solve.sh tests/test.sh

# Default: run the evaluation
CMD ["bash", "./tests/test.sh"]
