FROM python:3.14-slim-bookworm AS builder
WORKDIR /build
COPY requirements*.txt ./
RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.14-slim-bookworm
ENV PATH="/opt/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --create-home --uid 10001 booking
WORKDIR /srv
COPY --from=builder /opt/venv /opt/venv
COPY main.py alembic.ini ./
COPY app/ app/
COPY migrations/ migrations/
COPY stub_calendar/ stub_calendar/
USER booking
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
