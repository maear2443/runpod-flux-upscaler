#!/usr/bin/env python3
"""
RunPod Flux Upscaler 테스트 스크립트
"""

import requests
import json
import os
import time
import base64
from typing import Dict, Any

# 환경 변수에서 설정 읽기
RUNPOD_API_KEY = os.getenv("RUNPOD_API_KEY", "your_api_key_here")
ENDPOINT_ID = os.getenv("RUNPOD_ENDPOINT_ID", "your_endpoint_id_here")


def test_basic_generation():
    """기본 이미지 생성 테스트"""
    print("🎨 기본 이미지 생성 테스트...")
    
    payload = {
        "input": {
            "prompt": "beautiful sunset over mountains, highly detailed, professional photography",
            "negative_prompt": "low quality, blurry, distorted",
            "enable_upscale": True
        }
    }
    
    return send_request(payload)


def test_custom_parameters():
    """커스텀 파라미터 테스트"""
    print("⚙️ 커스텀 파라미터 테스트...")
    
    payload = {
        "input": {
            "prompt": "1girl, chibi style character, purple hair, hoodie, anime style, masterpiece",
            "negative_prompt": "low quality, bad anatomy, extra fingers",
            "width": 1152,
            "height": 648,
            "steps": 35,
            "cfg_scale": 4.5,
            "seed": 777,
            "sampler_name": "euler",
            "scheduler": "normal",
            "upscale_steps": 25,
            "upscale_cfg": 3.5,
            "upscale_denoise": 0.4,
            "enable_upscale": True
        }
    }
    
    return send_request(payload)

def test_no_upscale():
    """업스케일 없이 생성 테스트"""
    print("🖼️ 업스케일 없이 생성 테스트...")
    
    payload = {
        "input": {
            "prompt": "minimalist abstract art, geometric shapes, vibrant colors",
            "negative_prompt": "realistic, photographic",
            "width": 1024,
            "height": 1024,
            "steps": 25,
            "enable_upscale": False
        }
    }
    
    return send_request(payload)


def send_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    """RunPod API에 요청 전송"""
    url = f"https://api.runpod.ai/v2/{ENDPOINT_ID}/run"
    
    headers = {
        "Authorization": f"Bearer {RUNPOD_API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        # 요청 전송
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        job_data = response.json()
        job_id = job_data.get("id")
        
        print(f"✅ Job ID: {job_id}")
        print("⏳ 결과 대기 중...")
        
        # 결과 대기
        result = wait_for_result(job_id)
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"❌ 오류 발생: {e}")
        return None

def wait_for_result(job_id: str, max_wait: int = 300) -> Dict[str, Any]:
    """작업 완료 대기 및 결과 가져오기"""
    status_url = f"https://api.runpod.ai/v2/{ENDPOINT_ID}/status/{job_id}"
    
    headers = {
        "Authorization": f"Bearer {RUNPOD_API_KEY}"
    }
    
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        try:
            response = requests.get(status_url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            status = data.get("status")
            
            print(f"📊 상태: {status}")
            
            if status == "COMPLETED":
                return data.get("output")
            elif status == "FAILED":
                print(f"❌ 작업 실패: {data.get('error')}")
                return None
            
            time.sleep(5)  # 5초 대기
            
        except requests.exceptions.RequestException as e:
            print(f"❌ 상태 확인 오류: {e}")
            return None
    
    print("⏱️ 시간 초과")
    return None


def save_images(result: Dict[str, Any], prefix: str = "output"):
    """생성된 이미지 저장"""
    if not result or "images" not in result:
        print("❌ 저장할 이미지가 없습니다")
        return
    
    os.makedirs("outputs", exist_ok=True)
    
    for i, image_b64 in enumerate(result["images"]):
        image_data = base64.b64decode(image_b64)
        filename = f"outputs/{prefix}_{i}.png"
        
        with open(filename, "wb") as f:
            f.write(image_data)
        
        print(f"💾 이미지 저장됨: {filename}")


def main():
    """메인 테스트 실행"""
    print("🚀 RunPod Flux Upscaler 테스트 시작\n")
    
    # 1. 기본 생성 테스트
    result = test_basic_generation()
    if result:
        save_images(result, "basic")
        print(f"✅ 기본 테스트 완료\n")
    
    time.sleep(2)
    
    # 2. 커스텀 파라미터 테스트
    result = test_custom_parameters()
    if result:
        save_images(result, "custom")
        print(f"✅ 커스텀 테스트 완료\n")
    
    time.sleep(2)
    
    # 3. 업스케일 없이 테스트
    result = test_no_upscale()
    if result:
        save_images(result, "no_upscale")
        print(f"✅ 업스케일 없이 테스트 완료\n")
    
    print("🎉 모든 테스트 완료!")


if __name__ == "__main__":
    main()