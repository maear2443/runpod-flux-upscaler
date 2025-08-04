# RunPod Flux Upscaler Worker

ComfyUI를 사용한 Flux 이미지 생성 + 업스케일링 RunPod Serverless Worker

## 특징

- Flux 모델을 사용한 고품질 이미지 생성
- RealESRGAN을 사용한 4x 업스케일링
- 16:9 비율 지원 (YouTube 최적화)
- 파라미터 커스터마이징 가능

## 입력 파라미터

```json
{
  "input": {
    "prompt": "이미지 설명",
    "negative_prompt": "제외할 요소",
    "width": 1152,
    "height": 648,
    "seed": -1,
    "steps": 30,
    "cfg_scale": 4,
    "sampler_name": "euler",
    "scheduler": "normal",
    "upscale_steps": 20,
    "upscale_cfg": 3,
    "upscale_denoise": 0.35,
    "upscale_model": "RealESRGAN_x4plus.pth",
    "model": "flux1-dev.safetensors",
    "output_prefix": "flux_output",
    "enable_upscale": true
  }
}
```

## 파라미터 설명

- **prompt**: 생성할 이미지의 설명
- **negative_prompt**: 제외하고 싶은 요소들
- **width/height**: 기본 이미지 크기 (16:9 = 1152x648)
- **seed**: 시드값 (-1은 랜덤)
- **steps**: 샘플링 단계 수
- **cfg_scale**: Classifier Free Guidance 스케일
- **sampler_name**: 샘플러 종류 ("euler", "euler_a", "dpm++", etc.)
- **scheduler**: 스케줄러 종류 ("normal", "karras", "exponential", etc.)
- **upscale_steps**: 업스케일 시 추가 샘플링 단계
- **upscale_cfg**: 업스케일 시 CFG 스케일
- **upscale_denoise**: 업스케일 시 디노이즈 강도 (0-1)
- **upscale_model**: 업스케일 모델 파일명
- **model**: Flux 체크포인트 파일명
- **enable_upscale**: 업스케일 활성화 여부

## 설치 및 배포

### 1. Docker 이미지 빌드

```bash
docker build -t your-username/flux-upscaler:latest .
```

### 2. Docker Hub에 푸시

```bash
docker push your-username/flux-upscaler:latest
```

### 3. RunPod에서 사용

RunPod 콘솔에서 새로운 Serverless Endpoint를 생성하고 Docker 이미지를 지정합니다.

## 사용 예시

### 기본 사용법

```python
import requests

response = requests.post(
    "https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run",
    headers={
        "Authorization": "Bearer YOUR_API_KEY",
        "Content-Type": "application/json"
    },
    json={
        "input": {
            "prompt": "beautiful sunset over mountains, highly detailed",
            "negative_prompt": "low quality, blurry",
            "enable_upscale": True
        }
    }
)
```

### 커스텀 파라미터

```python
response = requests.post(
    "https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run",
    headers={
        "Authorization": "Bearer YOUR_API_KEY",
        "Content-Type": "application/json"
    },
    json={
        "input": {
            "prompt": "1girl, chibi style, purple hair, hoodie",
            "negative_prompt": "low quality, bad anatomy",
            "width": 1920,
            "height": 1080,
            "steps": 40,
            "cfg_scale": 5,
            "seed": 12345,
            "upscale_steps": 25,
            "upscale_denoise": 0.4
        }
    }
)
```

## 모델 파일 준비

Dockerfile에서 주석 처리된 모델 다운로드 부분을 실제 URL로 교체해야 합니다:

1. **Flux 모델**: Hugging Face나 다른 소스에서 flux1-dev.safetensors 다운로드
2. **CLIP 모델**: clip_l.safetensors, t5xxl_fp8_e4m3fn.safetensors
3. **VAE 모델**: ae.safetensors
4. **업스케일 모델**: RealESRGAN_x4plus.pth (이미 포함됨)

## 주의사항

- GPU 메모리 사용량이 높으므로 충분한 VRAM이 필요합니다
- 업스케일 시 처리 시간이 증가합니다
- 큰 해상도는 메모리 오류를 일으킬 수 있습니다

## 라이선스

이 프로젝트는 ComfyUI와 사용된 모델들의 라이선스를 따릅니다.