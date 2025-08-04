#!/bin/bash
# RunPod 배포 스크립트

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 환경 변수 확인
if [ -z "$DOCKER_USERNAME" ]; then
    echo -e "${RED}오류: DOCKER_USERNAME 환경 변수가 설정되지 않았습니다${NC}"
    exit 1
fi

if [ -z "$RUNPOD_API_KEY" ]; then
    echo -e "${YELLOW}경고: RUNPOD_API_KEY 환경 변수가 설정되지 않았습니다${NC}"
fi

# 버전 태그
VERSION=${1:-latest}
IMAGE_NAME="$DOCKER_USERNAME/flux-upscaler:$VERSION"

echo -e "${GREEN}🚀 RunPod Flux Upscaler 배포 시작${NC}"
echo "이미지: $IMAGE_NAME"

# 1. Docker 이미지 빌드
echo -e "\n${YELLOW}1. Docker 이미지 빌드 중...${NC}"
docker build -t $IMAGE_NAME .

if [ $? -ne 0 ]; then
    echo -e "${RED}Docker 빌드 실패!${NC}"
    exit 1
fi

# 2. Docker Hub에 푸시
echo -e "\n${YELLOW}2. Docker Hub에 푸시 중...${NC}"
docker push $IMAGE_NAME

if [ $? -ne 0 ]; then
    echo -e "${RED}Docker 푸시 실패!${NC}"
    exit 1
fi

echo -e "\n${GREEN}✅ 배포 완료!${NC}"
echo -e "이미지가 성공적으로 업로드되었습니다: $IMAGE_NAME"
echo -e "\n다음 단계:"
echo -e "1. RunPod 콘솔에 로그인하세요"
echo -e "2. Serverless > Endpoints에서 새 엔드포인트를 생성하세요"
echo -e "3. Container Image에 다음을 입력하세요: $IMAGE_NAME"
echo -e "4. GPU 타입을 선택하고 생성하세요"