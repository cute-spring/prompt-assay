# LLM Testing Framework Dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 安装Ollama（可选，用于本地测试）
RUN curl -fsSL https://ollama.ai/install.sh | sh

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建非root用户
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# 创建数据目录
RUN mkdir -p /app/data /app/test_reports

# 暴露端口（如果需要）
EXPOSE 8000

# 设置默认命令
CMD ["pytest", "tests/", "-v", "--html=test_reports/report.html"]