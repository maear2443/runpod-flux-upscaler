@echo off
echo ====================================
echo      Git 설치 도우미
echo ====================================
echo.
echo Git이 설치되지 않았습니다.
echo.
echo [1] Git 다운로드 페이지 열기
echo [2] 수동으로 설치하기
echo.
set /p choice="선택하세요 (1 또는 2): "

if "%choice%"=="1" (
    echo.
    echo Git 다운로드 페이지를 여는 중...
    start https://git-scm.com/download/win
    echo.
    echo 설치 방법:
    echo 1. 64-bit Git for Windows Setup 다운로드
    echo 2. 다운로드된 파일 실행
    echo 3. 설치 중 모든 기본값 선택 (Next 계속 클릭)
    echo 4. 설치 완료 후 이 창을 닫고 새 명령 프롬프트 열기
    echo.
) else (
    echo.
    echo 수동 설치 방법:
    echo 1. https://git-scm.com/download/win 접속
    echo 2. 64-bit Git for Windows Setup 다운로드
    echo 3. 설치 시 기본값 사용
    echo.
)

pause