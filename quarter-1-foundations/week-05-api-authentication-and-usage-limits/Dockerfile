
# 1. Start with an official Python image
FROM python:3.12-slim

# 2. Set the working directory
WORKDIR /app

# 3. Copy dependency list
COPY requirements.txt .

# 4. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy application source code
COPY src/ ./src/

# 6. Expose the API port
EXPOSE 8000

# 7. Start FastAPI using Uvicorn
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
