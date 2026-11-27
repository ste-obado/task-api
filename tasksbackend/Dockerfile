#layer1
#prepare the base image
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

#layer2
#installing dependencies
#user rooou
RUN useradd --create-home --appuser

COPY requirements.txt .
RUN pip install -r requirements.txt


#layer3
#copying the source code
COPY . .

#change ownership
RUN chown -R appuser:appuser /app

#layer4
#exposing the port
EXPOSE 8000

HEALTHCHECK --interval=30s \ --timeout=30s \--start-interval=5s \ --retries=3 \
        CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live')"

#layer5
#runnig the appplication
CMD ["uvicorn", "main:app", "--host","0.0.0.0","--port","8000",]
