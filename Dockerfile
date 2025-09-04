FROM python:3.11-slim-bullseye

WORKDIR /app

# 시스템 패키지 설치
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 프로젝트 파일 복사
COPY README.md pyproject.toml uv.lock ./

# uv 설치 및 의존성 설치
RUN pip install --no-cache-dir uv && \
    uv pip install --system -e .

# 소스 코드 복사
COPY . .

# 환경 변수 설정
ENV PYTHONPATH="/app/src/main"
ENV MODE="prod"

# 포트 노출
EXPOSE 8000

# 실행
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]