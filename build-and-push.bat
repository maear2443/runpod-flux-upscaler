@echo off
echo ====================================
echo   RunPod Flux Upscaler 빌드 도구
echo ====================================
echo.

REM Docker 실행 확인
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [오류] Docker가 설치되지 않았습니다!
    echo Docker Desktop을 설치해주세요: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

REM Docker 유저네임 설정
set /p DOCKER_USERNAME="Docker Hub 유저네임을 입력하세요 (예: maear): "
if "%DOCKER_USERNAME%"=="" (
    echo [오류] Docker Hub 유저네임이 필요합니다!
    pause
    exit /b 1
)

echo.
echo [1/4] Docker Hub 로그인 중...
docker login

echo.
echo [2/4] Docker 이미지 빌드 중... (오래 걸립니다!)
docker build -t %DOCKER_USERNAME%/flux-upscaler:latest .

if %errorlevel% neq 0 (
    echo [오류] Docker 빌드 실패!
    pause
    exit /b 1
)

echo.
echo [3/4] Docker Hub에 푸시 중...
docker push %DOCKER_USERNAME%/flux-upscaler:latest

if %errorlevel% neq 0 (
    echo [오류] Docker 푸시 실패!
    pause
    exit /b 1
)

echo.
echo [4/4] 완료!
echo.
echo ====================================
echo   ✅ 성공적으로 배포되었습니다!
echo ====================================
echo.
echo 다음 단계:
echo 1. RunPod.io에 로그인하세요
echo 2. Serverless → Create Endpoint
echo 3. Docker Image: %DOCKER_USERNAME%/flux-upscaler:latest
echo.
pause