# SPDX-FileCopyrightText: 2026 Maurizio Girometti
# SPDX-License-Identifier: AGPL-3.0-only
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    openssh-client rsync postgresql-client \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/forgia
# Log subito visibili in `docker logs` (e nella scheda Log della console):
# senza, Python bufferizza stdout e le righe di accesso arrivano a blocchi.
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY web ./web
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
