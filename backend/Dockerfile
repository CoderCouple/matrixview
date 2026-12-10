FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

# CPU-only torch keeps the image ~1 GB instead of ~5 GB with CUDA.
RUN pip install --index-url https://download.pytorch.org/whl/cpu torch \
 && pip install "fastapi>=0.110" "uvicorn>=0.29" "numpy>=1.26" "pyyaml>=6" "pandas>=3" "matplotlib>=3.9"

COPY flowviz ./flowviz

# FLOWVIZ_CORS_ORIGINS must include the Vercel frontend's origin.
ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uvicorn flowviz.server:app --host 0.0.0.0 --port ${PORT}"]
