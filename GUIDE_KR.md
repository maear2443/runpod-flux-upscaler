# 🚀 RunPod Flux Upscaler - 초보자 가이드

## 📋 준비사항 체크리스트

### 1. 계정 만들기 (무료)
- [ ] GitHub 계정: https://github.com
- [ ] Docker Hub 계정: https://hub.docker.com
- [ ] RunPod 계정: https://www.runpod.io

### 2. 소프트웨어 설치
- [ ] Git: https://git-scm.com/downloads
- [ ] Docker Desktop: https://www.docker.com/products/docker-desktop

---

## 🎯 Step-by-Step 가이드

### Step 1: GitHub에 코드 올리기

1. GitHub에 로그인
2. 우측 상단 '+' 버튼 → 'New repository' 클릭
3. Repository 이름: `runpod-flux-upscaler`
4. Public 선택 → Create repository

5. 명령 프롬프트(CMD) 열기:
```bash
cd C:\Users\maear\Downloads\Flux\runpod-flux-upscaler
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/maear/runpod-flux-upscaler.git
git push -u origin main
```

### Step 2: Docker Hub 준비

1. Docker Hub 로그인: https://hub.docker.com
2. 'Create Repository' 클릭
3. Repository 이름: `flux-upscaler`
4. Public 선택 → Create

### Step 3: Docker 이미지 빌드 및 푸시

1. Docker Desktop이 실행 중인지 확인
2. 명령 프롬프트에서:

```bash
# Docker Hub 로그인
docker login

# 이미지 빌드 (시간이 오래 걸립니다! ☕ 커피 한잔 하세요)
docker build -t maear/flux-upscaler:latest .

# 이미지 푸시
docker push maear/flux-upscaler:latest
```

### Step 4: RunPod 설정

1. RunPod 로그인: https://www.runpod.io
2. 좌측 메뉴에서 'Serverless' 클릭
3. 'Create Endpoint' 클릭
4. 설정:
   - Endpoint Name: `flux-upscaler`
   - Docker Image: `maear/flux-upscaler:latest`
   - GPU: 24GB 이상 권장 (RTX 3090, A5000 등)
   - Container Disk: 50GB
   - Min Workers: 0
   - Max Workers: 1

5. 'Create' 클릭

### Step 5: API 키 받기

1. RunPod 대시보드에서 'Settings' → 'API Keys'
2. 'Create API Key' 클릭
3. 키를 안전한 곳에 복사해두세요!

### Step 6: 테스트하기

1. `.env` 파일 만들기:
```bash
cd C:\Users\maear\Downloads\Flux\runpod-flux-upscaler
copy .env.example .env
```

2. `.env` 파일 편집 (메모장으로 열기):
```
RUNPOD_API_KEY=여기에_API_키_붙여넣기
RUNPOD_ENDPOINT_ID=여기에_엔드포인트_ID_붙여넣기
```

3. 테스트 실행:
```bash
python test_endpoint.py
```

---

## ❓ 자주 묻는 질문

### Q: Docker 빌드가 실패해요
A: 
- Docker Desktop이 실행 중인지 확인
- 인터넷 연결 확인
- 디스크 공간이 충분한지 확인 (최소 50GB)

### Q: 모델 다운로드가 안 돼요
A: Hugging Face 토큰이 필요할 수 있습니다:
1. https://huggingface.co 가입
2. Settings → Access Tokens
3. New token 생성
4. Dockerfile에 토큰 추가

### Q: GPU 메모리 부족 오류
A: 
- 더 큰 GPU 선택
- 이미지 크기 줄이기 (1024x576)
- 업스케일 비활성화

### Q: 비용이 얼마나 드나요?
A: RunPod 가격:
- RTX 3090: ~$0.44/시간
- 이미지 1장: ~$0.01-0.02
- 월 100장: ~$1-2

---

## 🎨 사용 예시

### 기본 사용:
```python
import requests

response = requests.post(
    "https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run",
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    json={
        "input": {
            "prompt": "cute anime girl with purple hair"
        }
    }
)
```

### 고급 설정:
```python
response = requests.post(
    "https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run",
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    json={
        "input": {
            "prompt": "masterpiece, best quality, 1girl, purple hair",
            "negative_prompt": "low quality, bad anatomy",
            "width": 1152,
            "height": 648,
            "steps": 30,
            "seed": 777
        }
    }
)
```

---

## 💡 팁

1. **첫 실행은 느립니다**: 모델 로딩 때문에 5-10분 걸릴 수 있어요
2. **콜드 스타트**: 첫 요청은 컨테이너 시작 때문에 1-2분 더 걸려요
3. **비용 절약**: Min Workers를 0으로 설정하면 사용하지 않을 때 비용이 0원
4. **빠른 응답**: Min Workers를 1로 하면 항상 대기 (비용 증가)

---

## 🆘 도움이 필요하면?

1. RunPod Discord: https://discord.gg/runpod
2. ComfyUI Discord: https://discord.gg/comfyui
3. 이슈 남기기: https://github.com/maear/runpod-flux-upscaler/issues

화이팅! 🎉