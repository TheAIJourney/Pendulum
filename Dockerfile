FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
# gcc and python3-dev are often needed for ta-lib or building numpy/pandas wheels
RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Install TA-Lib (C Library) - Optional but recommended if using ta-lib python wrapper
# Since user agreed to pandas_ta primarily, we might skip complex ta-lib install to keep image small and build fast
# But instructions included just in case
# RUN wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz && \
#     tar -xvzf ta-lib-0.4.0-src.tar.gz && \
#     cd ta-lib/ && \
#     ./configure --prefix=/usr && \
#     make && \
#     make install

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose Streamlit port
EXPOSE 8501

# Entry point handled by docker-compose usually, but default to help
CMD ["python", "main.py", "--help"]
