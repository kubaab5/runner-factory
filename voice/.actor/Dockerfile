FROM apify/actor-python:3.13
USER root
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg curl && rm -rf /var/lib/apt/lists/*
WORKDIR /usr/src/app
RUN mkdir -p model && cd model && B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0 \
 && curl -fsSL --retry 5 -O $B/kokoro-v1.0.onnx && curl -fsSL --retry 5 -O $B/voices-v1.0.bin && chmod -R a+rX .
RUN pip install --no-cache-dir "apify>=3,<4" kokoro-onnx==0.6.1 numpy
COPY . ./
CMD ["python3", "src/main.py"]
