FROM python:3.12-slim
WORKDIR /app
COPY final_project/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY . /app/repository
ENV PYTHONPATH=/app/repository
WORKDIR /app/repository
EXPOSE 8000 8502
