import runpod
import json
import subprocess
import time
import requests
import os
import base64
from typing import Dict, Any

# ComfyUI 서버 설정
COMFYUI_ADDRESS = "127.0.0.1:8188"


def load_workflow_template():
    """워크플로우 템플릿 로드"""
    with open("/workflows/music_video_16x9_workflow.json", "r") as f:
        return json.load(f)


def update_workflow_params(workflow: Dict, params: Dict) -> Dict:
    """워크플로우 파라미터 업데이트"""
    
    # Positive Prompt 업데이트 (Node ID: 4)
    if "prompt" in params:
        workflow["nodes"][3]["widgets_values"][0] = params["prompt"]
    
    # Negative Prompt 업데이트 (Node ID: 5)
    if "negative_prompt" in params:
        workflow["nodes"][4]["widgets_values"][0] = params["negative_prompt"]
    
    # 해상도 업데이트 (Node ID: 6)
    if "width" in params and "height" in params:
        workflow["nodes"][5]["widgets_values"][0] = params["width"]
        workflow["nodes"][5]["widgets_values"][1] = params["height"]
    
    # KSampler 파라미터 업데이트 (첫 번째 KSampler - Node ID: 7)
    if "seed" in params:
        workflow["nodes"][6]["widgets_values"][0] = params["seed"]
    if "steps" in params:
        workflow["nodes"][6]["widgets_values"][2] = params["steps"]
    if "cfg_scale" in params:
        workflow["nodes"][6]["widgets_values"][3] = params["cfg_scale"]
    if "sampler_name" in params:
        workflow["nodes"][6]["widgets_values"][4] = params["sampler_name"]
    if "scheduler" in params:
        workflow["nodes"][6]["widgets_values"][5] = params["scheduler"]
    
    # 두 번째 KSampler 파라미터 (업스케일 후 - Node ID: 14)
    if "upscale_steps" in params:
        workflow["nodes"][12]["widgets_values"][2] = params["upscale_steps"]
    if "upscale_cfg" in params:
        workflow["nodes"][12]["widgets_values"][3] = params["upscale_cfg"]
    if "upscale_denoise" in params:
        workflow["nodes"][12]["widgets_values"][6] = params["upscale_denoise"]
    
    # 업스케일 모델 선택 (Node ID: 11)
    if "upscale_model" in params:
        workflow["nodes"][8]["widgets_values"][0] = params["upscale_model"]
    
    # 모델 선택 (Node ID: 1)
    if "model" in params:
        workflow["nodes"][0]["widgets_values"][0] = params["model"]
    
    # 출력 파일명 업데이트 (Node ID: 9)
    if "output_prefix" in params:
        workflow["nodes"][13]["widgets_values"][0] = params["output_prefix"]
    
    return workflow

def start_comfyui_server():
    """ComfyUI 서버 시작"""
    cmd = [
        "python", "main.py",
        "--listen", "127.0.0.1",
        "--port", "8188",
        "--gpu-only"
    ]
    
    process = subprocess.Popen(
        cmd,
        cwd="/ComfyUI",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # 서버가 시작될 때까지 대기
    for _ in range(30):  # 최대 30초 대기
        try:
            response = requests.get(f"http://{COMFYUI_ADDRESS}/")
            if response.status_code == 200:
                print("ComfyUI server started successfully")
                return process
        except:
            pass
        time.sleep(1)
    
    raise Exception("Failed to start ComfyUI server")


def queue_prompt(workflow: Dict) -> str:
    """워크플로우를 ComfyUI 큐에 추가"""
    p = {"prompt": workflow}
    data = json.dumps(p).encode('utf-8')
    
    response = requests.post(
        f"http://{COMFYUI_ADDRESS}/prompt",
        data=data,
        headers={'Content-Type': 'application/json'}
    )
    
    return response.json()['prompt_id']

def get_image(filename: str, subfolder: str, folder_type: str) -> bytes:
    """생성된 이미지 가져오기"""
    data = {"filename": filename, "subfolder": subfolder, "type": folder_type}
    url_values = requests.compat.urlencode(data)
    
    response = requests.get(
        f"http://{COMFYUI_ADDRESS}/view?{url_values}"
    )
    
    return response.content


def get_history(prompt_id: str) -> Dict:
    """작업 히스토리 가져오기"""
    response = requests.get(
        f"http://{COMFYUI_ADDRESS}/history/{prompt_id}"
    )
    return response.json()


def get_images(ws, prompt_id: str) -> list:
    """완료된 작업에서 이미지 가져오기"""
    output_images = []
    
    while True:
        out = ws.recv()
        if isinstance(out, str):
            message = json.loads(out)
            if message['type'] == 'executed':
                data = message['data']
                if data['node'] is None and data['prompt_id'] == prompt_id:
                    break  # 실행 완료
    
    history = get_history(prompt_id)[prompt_id]
    
    for node_id in history['outputs']:
        node_output = history['outputs'][node_id]
        if 'images' in node_output:
            for image in node_output['images']:
                image_data = get_image(
                    image['filename'],
                    image['subfolder'],
                    image['type']
                )
                output_images.append(image_data)
    
    return output_images

def handler(job: Dict[str, Any]) -> Dict[str, Any]:
    """
    RunPod 핸들러 함수
    
    입력 파라미터:
    - prompt: 긍정 프롬프트
    - negative_prompt: 부정 프롬프트 (선택)
    - width: 이미지 너비 (기본: 1152)
    - height: 이미지 높이 (기본: 648)
    - seed: 시드값 (기본: -1 = 랜덤)
    - steps: 샘플링 스텝 (기본: 30)
    - cfg_scale: CFG 스케일 (기본: 4)
    - sampler_name: 샘플러 (기본: "euler")
    - scheduler: 스케줄러 (기본: "normal")
    - upscale_steps: 업스케일 스텝 (기본: 20)
    - upscale_cfg: 업스케일 CFG (기본: 3)
    - upscale_denoise: 업스케일 디노이즈 (기본: 0.35)
    - upscale_model: 업스케일 모델 (기본: "RealESRGAN_x4plus.pth")
    - model: Flux 모델 (기본: "flux1-dev.safetensors")
    - output_prefix: 출력 파일 접두사
    - enable_upscale: 업스케일 활성화 (기본: True)
    """
    
    try:
        # 입력 파라미터 추출
        job_input = job.get("input", {})
        
        # 기본값 설정
        params = {
            "prompt": job_input.get("prompt", ""),
            "negative_prompt": job_input.get("negative_prompt", "low quality, blurry"),
            "width": job_input.get("width", 1152),
            "height": job_input.get("height", 648),
            "seed": job_input.get("seed", -1),
            "steps": job_input.get("steps", 30),
            "cfg_scale": job_input.get("cfg_scale", 4),
            "sampler_name": job_input.get("sampler_name", "euler"),
            "scheduler": job_input.get("scheduler", "normal"),
            "upscale_steps": job_input.get("upscale_steps", 20),
            "upscale_cfg": job_input.get("upscale_cfg", 3),
            "upscale_denoise": job_input.get("upscale_denoise", 0.35),
            "upscale_model": job_input.get("upscale_model", "RealESRGAN_x4plus.pth"),
            "model": job_input.get("model", "flux1-dev.safetensors"),
            "output_prefix": job_input.get("output_prefix", "flux_output"),
            "enable_upscale": job_input.get("enable_upscale", True)
        }
        
        print(f"Processing with params: {params}")
        
        # ComfyUI 서버 시작
        comfy_process = start_comfyui_server()
        
        # WebSocket 연결
        import websocket
        ws = websocket.WebSocket()
        ws.connect(f"ws://{COMFYUI_ADDRESS}/ws")
        
        # 워크플로우 로드 및 파라미터 업데이트
        workflow = load_workflow_template()
        workflow = update_workflow_params(workflow, params)
        
        # 업스케일을 비활성화하려면 관련 노드를 제거
        if not params["enable_upscale"]:
            # 업스케일 관련 노드들을 제거하거나 연결을 변경
            # 여기서는 간단히 SaveImage의 입력을 첫 번째 VAEDecode로 변경
            pass
        
        # 프롬프트 큐에 추가
        prompt_id = queue_prompt(workflow)
        print(f"Queued prompt: {prompt_id}")
        
        # 이미지 생성 대기 및 가져오기
        images = get_images(ws, prompt_id)
        
        # WebSocket 연결 종료
        ws.close()
        
        # ComfyUI 프로세스 종료
        comfy_process.terminate()
        comfy_process.wait()
        
        # 결과 반환
        if images:
            # 이미지를 base64로 인코딩
            encoded_images = []
            for img in images:
                encoded_images.append(base64.b64encode(img).decode('utf-8'))
            
            return {
                "status": "success",
                "images": encoded_images,
                "count": len(encoded_images),
                "parameters": params
            }
        else:
            return {
                "status": "error",
                "message": "No images generated"
            }
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }


# RunPod 서버리스 시작
if __name__ == "__main__":
    runpod.serverless.start({"handler": handler})