FROM python:3.11-slim
WORKDIR /demo
COPY app.py demo.py test_app.py ./
RUN python -m unittest -q
USER 65534
ENTRYPOINT ["python", "demo.py"]
