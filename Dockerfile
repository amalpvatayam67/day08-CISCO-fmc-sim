FROM python:3.11-slim
WORKDIR /app
ENV DEBIAN_FRONTEND=noninteractive

COPY server.py /app/server.py
COPY entrypoint.sh /app/entrypoint.sh
COPY exploit.sh /app/exploit.sh
RUN chmod +x /app/entrypoint.sh /app/exploit.sh

EXPOSE 8444

HEALTHCHECK --interval=30s --timeout=3s \
    CMD python3 -c "import socket,s; s=socket.socket(); s.settimeout(1); s.connect(('127.0.0.1',8444)); s.close()" || exit 1

ENTRYPOINT ["/app/entrypoint.sh"]
