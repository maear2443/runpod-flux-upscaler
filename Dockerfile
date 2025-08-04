FROM runpod/pytorch:2.1.0-py3.10-cuda12.1.0-devel-ubuntu22.04

# 시스템 패키지 설치
RUN apt-get update && apt-get install -y \
    git \
    python3-pip \
    python3-dev \
    libgl1-mesa-glx \
    libglib2.0-0 \
    wget \
    && rm -rf /var/lib/apt/lists/*

# ComfyUI 설치
WORKDIR /
RUN git clone https://github.com/comfyanonymous/ComfyUI.git
WORKDIR /ComfyUI

# ComfyUI 요구사항 설치
RUN pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
RUN pip install -r requirements.txt

# RunPod 및 추가 패키지 설치
RUN pip install runpod websocket-client

# 모델 디렉토리 생성
RUN mkdir -p models/checkpoints models/clip models/vae models/upscale_models

# Flux 모델 다운로드 (Hugging Face에서)
# 주의: 실제 사용시 토큰이 필요할 수 있습니다
RUN apt-get install -y git-lfs && \
    git lfs install

# FLUX.1-dev 모델 (약 23GB)
# 옵션 1: Hugging Face CLI 사용 (권장)
RUN pip install huggingface-hub && \
    python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='black-forest-labs/FLUX.1-dev', local_dir='/tmp/flux', allow_patterns=['flux1-dev.safetensors'])" && \
    mv /tmp/flux/flux1-dev.safetensors models/checkpoints/

# CLIP 모델 다운로드
RUN wget -O models/clip/clip_l.safetensors \
    "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors"

RUN wget -O models/clip/t5xxl_fp8_e4m3fn.safetensors \
    "https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors"

# VAE 모델 다운로드  
RUN wget -O models/vae/ae.safetensors \
    "https://huggingface.co/black-forest-labs/FLUX.1-schnell/resolve/main/ae.safetensors"
# 업스케일 모델 다운로드
RUN wget -O models/upscale_models/RealESRGAN_x4plus.pth \
    "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth"

# 워크플로우 디렉토리 생성 및 복사
RUN mkdir -p /workflows
COPY workflows/music_video_16x9_workflow.json /workflows/

# 핸들러 스크립트 복사
COPY handler.py /handler.py

# 작업 디렉토리 설정
WORKDIR /

# 환경 변수 설정
ENV PYTHONUNBUFFERED=1
ENV CUDA_VISIBLE_DEVICES=0

# RunPod 핸들러 실행
CMD ["python", "-u", "/handler.py"]