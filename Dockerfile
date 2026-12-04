# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
FROM node:22-bookworm-slim AS ui
WORKDIR /ui
COPY web/ .
RUN npm install --no-audit --no-fund && npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
COPY --from=ui /ui/dist web/dist
RUN useradd --create-home analyst && chown -R analyst:analyst /app
USER analyst
EXPOSE 8000
CMD ["python","-m","uvicorn","app:app","--host","0.0.0.0","--port","8000"]
