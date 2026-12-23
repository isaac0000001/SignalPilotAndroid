FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN addgroup --system apex && adduser --system --ingroup apex apex
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY apextrade_api ./apextrade_api\nCOPY web ./web
USER apex
EXPOSE 8000
CMD ["uvicorn", "apextrade_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
