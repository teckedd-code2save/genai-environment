# Base Linux image
FROM ubuntu:22.04

# Update package index and install prerequisites used by the installer
RUN apt-get update && apt-get install -y curl gnupg git && \
    apt-get install zstd

# Set OLLAMA_HOST to 0.0.0.0 to accept connections from outside the container
ENV OLLAMA_HOST=0.0.0.0

# Install Ollama 
# 1. Download the installer script (-f: fail on errors, -sS: silent but show errors, -L: follow redirects)
# 2. Run it
# 3. Clean up to keep the image small
RUN curl -fsSL https://ollama.com/install.sh -o install.sh && \
    sh install.sh && \
    rm install.sh

# Expose Ollama's default HTTP port
EXPOSE 11434

# Start the Ollama server on container launch
CMD ["ollama", "serve"]
