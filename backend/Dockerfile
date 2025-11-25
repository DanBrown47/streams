FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update -o Acquire::ForceIPv4=true

RUN apt-get install -y \
    postgresql-client \
    musl-dev \
    libpq-dev 

RUN  apt-get install -y \
    gcc \ 
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

 # install netcat-openbsd for wait-for-it.sh

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# We might have to remove the perms for manage.py in this case 
RUN chmod +x /app/manage.py 


EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "streamflix.wsgi:application"]
