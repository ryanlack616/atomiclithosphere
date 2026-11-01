FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py formula_engine.py index.html explore.html ./
COPY data/ data/
COPY assets/ assets/

EXPOSE 8801

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8801"]
