FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir pyyaml
COPY agentguard/ agentguard/
COPY policies/ policies/
COPY data/kb/ data/kb/
COPY scripts/ scripts/
RUN bash scripts/seed.sh
CMD ["sleep", "infinity"]
