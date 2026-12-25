FROM apify/actor-python:3.13
USER root
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg curl bzip2 && rm -rf /var/lib/apt/lists/*
WORKDIR /usr/src/app
RUN mkdir -p model && cd model && B=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models \
 && curl -fsSL --retry 5 -O $B/silero_vad.onnx \
 && curl -fsSL --retry 5 $B/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2 | tar xj \
 && mv sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8 asr && rm -rf asr/test_wavs && chmod -R a+rX .
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . ./
CMD ["python3", "src/main.py"]
