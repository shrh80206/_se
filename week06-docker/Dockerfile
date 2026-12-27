# Week 06 Docker 作業：Python 應用程式映像檔
# 使用官方 slim 映像檔，體積較小、攻擊面也較小。
FROM python:3.12-slim

# 不要產生 .pyc、讓 log 即時輸出（方便 docker compose logs 查看）
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_HOST=0.0.0.0 \
    APP_PORT=8000

WORKDIR /app

# 本作業只用 Python 標準函式庫，沒有外部套件，
# 因此不需要 requirements.txt，也不需要 pip install。
COPY app.py ./

# 以非 root 使用者執行，降低容器被攻破時的影響範圍
RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# 健康檢查：只用標準函式庫 urllib，不必在 slim 映像檔另外裝 curl
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"

CMD ["python", "app.py"]
