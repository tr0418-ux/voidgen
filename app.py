import streamlit as st
import pandas as pd
import requests
import io
import os
import re
import zipfile
import time
import traceback
from PIL import Image
import base64

# ----------------------------------------------------
# 1. 페이지 및 스타일 설정
# ----------------------------------------------------
st.set_page_config(
    page_title="Bulk Image Generator (대량 이미지 생성기)",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

bg_css = ""
try:
    bg_img_path = os.path.join(os.path.dirname(__file__), "space_meteor_bg.png")
    if os.path.exists(bg_img_path):
        with open(bg_img_path, 'rb') as f:
            bin_str = base64.b64encode(f.read()).decode()
        bg_css = f"""
        <style>
        .stApp::before {{
            content: "" !important;
            position: fixed !important;
            top: 0 !important; left: 0 !important;
            width: 100vw !important; height: 100vh !important;
            z-index: -999 !important;
            background-image: url("data:image/png;base64,{bin_str}") !important;
            background-size: cover !important;
            background-position: center !important;
            background-repeat: no-repeat !important;
            background-attachment: fixed !important;
            filter: blur(3px) brightness(0.4) !important;
        }}
        .stApp::after {{
            content: "" !important;
            position: fixed !important;
            top: 0 !important; left: 0 !important;
            width: 100vw !important; height: 100vh !important;
            z-index: -998 !important;
            background: linear-gradient(135deg,rgba(5,5,20,0.85) 0%,rgba(10,5,30,0.80) 50%,rgba(5,10,25,0.85) 100%) !important;
            pointer-events: none !important;
        }}
        </style>
        """
    else:
        bg_css = "<style>.stApp { background-color: #05050F !important; }</style>"
except Exception:
    bg_css = "<style>.stApp { background-color: #05050F !important; }</style>"

st.markdown(bg_css, unsafe_allow_html=True)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Rajdhani:wght@600;700&display=swap');

    html, body { background-color: #05050F !important; font-family: 'Inter', sans-serif !important; color: #FFFFFF !important; }
    [data-testid="stAppViewContainer"], .main, .stApp { background-color: transparent !important; background: transparent !important; }
    [data-testid="stAppViewBlockContainer"] { max-width: 1100px !important; margin: 0 auto !important; padding-top: 40px !important; padding-bottom: 60px !important; }
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #05050F; }
    ::-webkit-scrollbar-thumb { background: #7C3AED; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #C026D3; }

    [data-testid="stSidebar"] { background-color: rgba(5,5,15,0.90) !important; backdrop-filter: blur(20px) !important; border-right: 1px solid rgba(124,58,237,0.15) !important; }
    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-top: 10px !important; padding-left: 8px !important; padding-right: 8px !important; background-color: transparent !important; }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0px !important; }
    [data-testid="stSidebar"] [data-testid="stExpander"] { background-color: rgba(10,10,20,0.3) !important; border: none !important; border-bottom: 1px solid rgba(124,58,237,0.15) !important; border-radius: 0px !important; margin-bottom: 0px !important; margin-top: 0px !important; padding: 0px !important; box-shadow: none !important; }
    [data-testid="stSidebar"] [data-testid="stExpander"] details { border: none !important; padding: 0 !important; }
    [data-testid="stSidebar"] [data-testid="stExpander"] [data-testid="stExpanderDetails"] { padding: 12px 8px !important; background-color: transparent !important; border: none !important; }
    [data-testid="stSidebar"] [data-testid="stExpander"] details summary { background-color: transparent !important; color: #A78BFA !important; font-family: 'Rajdhani', sans-serif !important; font-weight: 700 !important; text-transform: uppercase !important; letter-spacing: 2px !important; font-size: 11px !important; padding: 12px 8px !important; margin: 0 !important; border: none !important; }
    [data-testid="stSidebar"] [data-testid="stExpander"] details summary:hover { color: #FFFFFF !important; }
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] { border-left: 2px solid #7C3AED !important; background-color: rgba(15,15,26,0.3) !important; }
    [data-testid="stSidebar"] [data-testid="stExpander"] details summary svg { color: #7C3AED !important; fill: currentColor !important; }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p { color: #A78BFA !important; font-size: 13px !important; font-weight: 500 !important; text-shadow: 0 0 10px rgba(124,58,237,0.5) !important; }

    div[data-baseweb="input"], div[data-baseweb="select"], div[data-baseweb="base-input"] { background-color: rgba(15,15,26,0.8) !important; border: 1px solid rgba(124,58,237,0.2) !important; border-bottom: 2px solid #7C3AED !important; border-radius: 12px !important; color: #FFFFFF !important; padding: 2px !important; box-shadow: 0 4px 10px rgba(124,58,237,0.25),0 6px 20px rgba(59,130,246,0.15) !important; transition: all 0.3s ease !important; }
    div[data-baseweb="input"]:focus-within, div[data-baseweb="select"]:focus-within, div[data-baseweb="base-input"]:focus-within { border-color: rgba(124,58,237,0.2) !important; border-bottom-color: #3B82F6 !important; box-shadow: 0 6px 25px rgba(124,58,237,0.6),0 12px 50px rgba(59,130,246,0.3) !important; }
    input { color: #FFFFFF !important; font-family: 'Inter', sans-serif !important; }
    div[role="listbox"] { background-color: #0F0F1A !important; border: 1px solid rgba(124,58,237,0.2) !important; color: #FFFFFF !important; border-radius: 12px !important; }
    div[role="option"]:hover { background-color: rgba(124,58,237,0.2) !important; }
    [data-testid="stHeader"] { background-color: transparent !important; }

    div[data-testid="stSlider"] [role="slider"] { background-color: #7C3AED !important; border: 2px solid #FFFFFF !important; }
    div[data-testid="stSlider"] div[role="presentation"] > div { background-color: #7C3AED !important; }

    .section-title { font-family: 'Rajdhani', sans-serif; font-size: 14px; font-weight: 700; color: #FFFFFF; letter-spacing: 2px; border-left: 3px solid #7C3AED; padding-left: 10px; margin-top: 25px; margin-bottom: 20px; text-transform: uppercase; display: flex; align-items: center; text-shadow: 0 0 10px rgba(124,58,237,0.5) !important; }
    .section-num { color: #C026D3; margin-right: 8px; }
    label, [data-testid="stExpander"] details summary { text-shadow: 0 0 10px rgba(124,58,237,0.5) !important; }

    [data-testid="stExpander"], .status-card { background: rgba(8,8,20,0.85) !important; backdrop-filter: blur(12px) !important; border: 1px solid rgba(124,58,237,0.3) !important; border-radius: 16px !important; box-shadow: none !important; padding: 20px !important; margin-bottom: 20px !important; }
    [data-testid="stExpander"] details summary { font-family: 'Rajdhani', sans-serif !important; font-weight: 700 !important; color: #A78BFA !important; text-transform: uppercase; letter-spacing: 1px; }

    /* Metrics */
    [data-testid="stMetric"] { display: flex !important; flex-direction: column-reverse !important; align-items: center !important; text-align: center !important; }
    [data-testid="stMetricLabel"] { color: #A78BFA !important; font-family: 'Inter', sans-serif !important; font-weight: 600 !important; font-size: 11px !important; letter-spacing: 1px; text-transform: uppercase; margin-top: 6px !important; }
    [data-testid="stMetricValue"] { font-family: 'Rajdhani', sans-serif !important; font-weight: 700 !important; font-size: 48px !important; line-height: 1.1 !important; text-shadow: 0 0 15px currentColor !important; }
    div[data-testid="column"]:nth-of-type(1) [data-testid="stMetricValue"] { color: #00FF88 !important; }
    div[data-testid="column"]:nth-of-type(2) [data-testid="stMetricValue"] { color: #FF3366 !important; }
    div[data-testid="column"]:nth-of-type(3) [data-testid="stMetricValue"] { color: #FFFFFF !important; }
    div[data-testid="column"]:nth-of-type(4) [data-testid="stMetricValue"] { color: #A78BFA !important; }

    [data-testid="stFileUploader"] { background: rgba(8,8,20,0.85) !important; backdrop-filter: blur(12px) !important; border: 1px solid rgba(124,58,237,0.3) !important; border-radius: 16px !important; padding: 30px !important; box-shadow: 0 4px 20px rgba(124,58,237,0.6),0 8px 40px rgba(59,130,246,0.3) !important; transition: all 0.3s ease; }
    [data-testid="stFileUploader"]:hover { border-color: rgba(124,58,237,0.2) !important; border-bottom-color: #3B82F6 !important; box-shadow: 0 6px 30px rgba(124,58,237,0.8),0 12px 60px rgba(59,130,246,0.5) !important; }
    [data-testid="stFileUploader"] section { background-color: transparent !important; }
    [data-testid="stFileUploader"] label { color: #A78BFA !important; font-family: 'Rajdhani', sans-serif !important; font-weight: 700 !important; font-size: 15px !important; letter-spacing: 1px; }
    [data-testid="stFileUploader"] button { background-color: rgba(124,58,237,0.1) !important; border: 1px solid rgba(124,58,237,0.4) !important; border-radius: 8px !important; color: #FFFFFF !important; transition: all 0.3s ease !important; }
    [data-testid="stFileUploader"] button:hover { background: linear-gradient(135deg, #C026D3 0%, #7C3AED 100%) !important; border-color: transparent !important; box-shadow: 0 4px 15px rgba(124,58,237,0.4) !important; }

    .stButton>button { width: 100%; background-color: rgba(19,19,31,0.8) !important; border: 1px solid rgba(124,58,237,0.3) !important; color: #FFFFFF !important; border-radius: 12px !important; padding: 12px 24px !important; font-family: 'Rajdhani', sans-serif !important; font-weight: 700 !important; font-size: 15px !important; transition: all 0.3s cubic-bezier(0.16,1,0.3,1) !important; text-transform: uppercase; letter-spacing: 1px; }
    .stButton>button:hover { border-color: #7C3AED !important; transform: translateY(-2px); box-shadow: 0 4px 15px rgba(124,58,237,0.2) !important; color: #FFFFFF !important; }

    div[data-testid="column"]:nth-of-type(1) button { background: linear-gradient(135deg, #7C3AED 0%, #3B82F6 100%) !important; border: none !important; color: #FFFFFF !important; font-size: 16px !important; font-weight: 700 !important; border-radius: 12px !important; box-shadow: 0 0 25px rgba(124,58,237,0.7),0 0 50px rgba(59,130,246,0.4) !important; transition: all 0.3s cubic-bezier(0.16,1,0.3,1) !important; }
    div[data-testid="column"]:nth-of-type(1) button:hover { box-shadow: 0 0 50px rgba(124,58,237,1.0),0 0 100px rgba(59,130,246,0.6) !important; transform: translateY(-2px) !important; }
    div[data-testid="column"]:nth-of-type(2) button { background-color: transparent !important; border: 1px solid rgba(255,51,102,0.4) !important; color: #FF3366 !important; box-shadow: none !important; }
    div[data-testid="column"]:nth-of-type(2) button:hover { background-color: rgba(255,51,102,0.08) !important; border-color: #FF3366 !important; box-shadow: 0 4px 15px rgba(255,51,102,0.2) !important; transform: translateY(-2px); }

    [data-testid="stProgress"] > div { background-color: rgba(255,255,255,0.1) !important; border: none !important; border-radius: 4px !important; height: 4px !important; }
    [data-testid="stProgressValue"], div[role="progressbar"] > div > div { background: linear-gradient(90deg, #7C3AED 0%, #3B82F6 100%) !important; box-shadow: 0 0 10px #7C3AED, 0 0 20px #3B82F6 !important; border-radius: 4px !important; }

    div[data-testid="stAlert"] { background-color: rgba(19,19,31,0.7) !important; border: none !important; border-radius: 12px !important; }
    div[data-testid="stAlert"]:has(svg[data-testid="stNotificationIconSuccess"]) { border-bottom: 2px solid #00FF88 !important; color: #00FF88 !important; }
    div[data-testid="stAlert"]:has(svg[data-testid="stNotificationIconError"]) { border-bottom: 2px solid #FF3366 !important; color: #FF3366 !important; }
    div[data-testid="stAlert"]:has(svg[data-testid="stNotificationIconWarning"]) { border-bottom: 2px solid #F59E0B !important; color: #F59E0B !important; }
    div[data-testid="stAlert"]:has(svg[data-testid="stNotificationIconInfo"]) { border-bottom: 2px solid #3B82F6 !important; color: #3B82F6 !important; }

    div[data-testid="column"] img { border: 1px solid rgba(124,58,237,0.2) !important; border-radius: 12px !important; transition: all 0.3s cubic-bezier(0.16,1,0.3,1) !important; }
    div[data-testid="column"] img:hover { border-color: #7C3AED !important; box-shadow: 0 8px 24px rgba(124,58,237,0.3) !important; transform: scale(1.02); }

    .cyber-header { display: flex; flex-direction: column; align-items: center; justify-content: center; position: relative; padding: 30px 0; margin-bottom: 40px; border-bottom: 1px solid rgba(124,58,237,0.15); }
    .header-title-container { display: flex; align-items: center; gap: 12px; }
    .header-icon { width: 32px; height: 32px; color: #C026D3; filter: drop-shadow(0 0 8px rgba(192,38,211,0.6)); }
    .header-logo { font-family: 'Rajdhani', sans-serif; font-size: 48px; font-weight: 700; text-transform: uppercase; color: #FFFFFF; letter-spacing: 6px; text-shadow: 0 0 20px rgba(124,58,237,0.8),0 0 40px rgba(59,130,246,0.4) !important; }
    .header-slogan { font-family: 'Inter', sans-serif; font-size: 12px; color: #A78BFA; letter-spacing: 3px; margin-top: 8px; text-transform: uppercase; font-weight: 600; opacity: 0.8; }
    .header-badge { position: absolute; top: 30px; right: 0; background: transparent; border: 1px solid rgba(124,58,237,0.4); color: #A78BFA; padding: 4px 12px; border-radius: 8px; font-family: 'Rajdhani', sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 1.5px; }

    div[data-testid="stTabs"] { border-bottom: 1px solid rgba(124,58,237,0.2) !important; margin-bottom: 30px !important; width: 100% !important; }
    button[data-baseweb="tab"] { background-color: rgba(8,8,20,0.8) !important; color: #A78BFA !important; font-family: 'Rajdhani', sans-serif !important; font-weight: 700 !important; text-transform: uppercase !important; letter-spacing: 2px !important; padding: 12px 24px !important; border: 1px solid rgba(124,58,237,0.1) !important; border-bottom: none !important; border-top-left-radius: 8px !important; border-top-right-radius: 8px !important; margin-right: 4px !important; transition: all 0.3s ease !important; position: relative !important; }
    button[data-baseweb="tab"]:hover { color: #FFFFFF !important; background-color: rgba(124,58,237,0.15) !important; }
    button[data-baseweb="tab"][aria-selected="true"] { color: #FFFFFF !important; background-color: rgba(20,20,35,0.9) !important; border: 1px solid rgba(124,58,237,0.3) !important; border-bottom: 3px solid transparent !important; }
    button[data-baseweb="tab"][aria-selected="true"]::after { content: "" !important; position: absolute !important; bottom: 0 !important; left: 0 !important; width: 100% !important; height: 3px !important; background: linear-gradient(to right, #7C3AED, #3B82F6) !important; }

    .single-generate-container { max-width: 800px !important; margin: 0 auto !important; padding: 10px 0 !important; }
    .loading-container { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 60px 0; }
    .loading-logo { font-family: 'Rajdhani', sans-serif; font-size: 36px; font-weight: 700; letter-spacing: 6px; color: #FFFFFF; text-shadow: 0 0 20px rgba(124,58,237,0.8); animation: pulse-glow 1.5s infinite alternate ease-in-out; }
    .loading-text { font-family: 'Inter', sans-serif; font-size: 13px; color: #A78BFA; letter-spacing: 2px; text-transform: uppercase; margin-top: 15px; opacity: 0.8; }
    @keyframes pulse-glow { 0% { transform: scale(0.95); text-shadow: 0 0 10px rgba(124,58,237,0.5), 0 0 20px rgba(59,130,246,0.3); } 100% { transform: scale(1.05); text-shadow: 0 0 30px rgba(124,58,237,1.0), 0 0 60px rgba(59,130,246,0.6); } }

    .image-preview-wrapper { display: flex; justify-content: center; margin-top: 30px; margin-bottom: 30px; width: 100%; }
    .image-card-container { position: relative; border-radius: 16px; overflow: hidden; border: 1px solid rgba(124,58,237,0.2); box-shadow: 0 4px 20px rgba(0,0,0,0.5); transition: all 0.3s ease; width: 100%; }
    .image-card-container:hover { border-color: #7C3AED; box-shadow: 0 8px 30px rgba(124,58,237,0.3); }
    .img-preview { display: block; width: 100%; height: auto; max-height: 550px; object-fit: contain; background-color: #0A0A0F; }
    .download-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background-color: rgba(15,15,26,0.65); display: flex; align-items: center; justify-content: center; opacity: 0; transition: opacity 0.3s ease; text-decoration: none; }
    .image-card-container:hover .download-overlay { opacity: 1; }
    .overlay-icon { width: 48px; height: 48px; color: #FFFFFF; filter: drop-shadow(0 0 10px rgba(124,58,237,0.8)); transition: transform 0.2s ease; }
    .download-overlay:hover .overlay-icon { transform: scale(1.1); }
    .image-grid-container { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; margin-top: 30px; margin-bottom: 30px; width: 100%; }
    @media (max-width: 768px) { .image-grid-container { grid-template-columns: 1fr; } }

    div[class*="st-key-single_generate_btn"] button { background: linear-gradient(135deg, #7C3AED 0%, #3B82F6 100%) !important; border: none !important; color: #FFFFFF !important; font-size: 16px !important; font-weight: 700 !important; border-radius: 12px !important; box-shadow: 0 0 25px rgba(124,58,237,0.7),0 0 50px rgba(59,130,246,0.4) !important; transition: all 0.3s cubic-bezier(0.16,1,0.3,1) !important; width: 100% !important; }
    div[class*="st-key-single_generate_btn"] button:hover { box-shadow: 0 0 50px rgba(124,58,237,1.0),0 0 100px rgba(59,130,246,0.6) !important; transform: translateY(-2px) !important; }
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------
# 2. 헬퍼 함수
# ----------------------------------------------------
def sanitize_filename(prompt, index, sub_index=0):
    clean = re.sub(r'[\\/*?:"<>|]', "", prompt)
    clean = re.sub(r'\s+', "_", clean).strip("_")
    truncated = clean[:30]
    return f"{index:04d}_{truncated}_{sub_index}"

def pil_to_base64(img):
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()


# ----------------------------------------------------
# 3. API 호출 함수
# ----------------------------------------------------
def generate_gemini_image(api_key, prompt, aspect_ratio, number_of_images, model="imagen-3.0-generate-002"):
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=api_key)
    result_images = []
    response = client.models.generate_images(
        model=model,
        prompt=prompt,
        config=types.GenerateImagesConfig(
            number_of_images=number_of_images,
            aspect_ratio=aspect_ratio,
            output_mime_type="image/png"
        )
    )
    if not response.generated_images:
        raise Exception("Gemini API에서 이미지를 반환하지 않았습니다. 검열 또는 프롬프트 차단 가능성이 있습니다.")
    for generated_image in response.generated_images:
        img_bytes = generated_image.image.image_bytes
        image = Image.open(io.BytesIO(img_bytes))
        result_images.append(image)
    return result_images


def generate_openai_image(api_key, prompt, size, number_of_images, model="dall-e-3", quality="standard"):
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    result_images = []
    if model == "dall-e-3":
        # DALL-E 3는 n=1만 지원 → 루프로 처리
        for i in range(number_of_images):
            response = client.images.generate(
                model=model,
                prompt=prompt,
                size=size,
                quality=quality,
                n=1
            )
            img_url = response.data[0].url
            img_res = requests.get(img_url, timeout=30)
            if img_res.status_code == 200:
                image = Image.open(io.BytesIO(img_res.content))
                result_images.append(image)
            else:
                raise Exception(f"OpenAI 이미지 다운로드 실패 (HTTP {img_res.status_code})")
    else:  # dall-e-2: n>1 지원
        response = client.images.generate(
            model=model,
            prompt=prompt,
            size=size,
            n=number_of_images
        )
        for data in response.data:
            img_url = data.url
            img_res = requests.get(img_url, timeout=30)
            if img_res.status_code == 200:
                image = Image.open(io.BytesIO(img_res.content))
                result_images.append(image)
            else:
                raise Exception(f"OpenAI DALL-E 2 이미지 다운로드 실패 (HTTP {img_res.status_code})")
    return result_images


def generate_stability_image(api_key, prompt, aspect_ratio, number_of_images, model="core", output_format="png"):
    result_images = []

    # ✅ SDXL 1.0은 별도 v1 엔드포인트 사용
    if model == "sdxl-1.0":
        url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        # aspect_ratio → 해상도 매핑
        ar_to_size = {
            "1:1":  (1024, 1024),
            "16:9": (1344, 768),
            "9:16": (768, 1344),
            "4:3":  (1152, 896),
            "3:4":  (896, 1152),
            "3:2":  (1216, 832),
            "2:3":  (832, 1216),
        }
        w, h = ar_to_size.get(aspect_ratio, (1024, 1024))
        for i in range(number_of_images):
            body = {
                "text_prompts": [{"text": prompt, "weight": 1}],
                "cfg_scale": 7,
                "width": w,
                "height": h,
                "samples": 1,
                "steps": 30,
            }
            response = requests.post(url, headers=headers, json=body, timeout=60)
            if response.status_code == 200:
                data = response.json()
                for artifact in data.get("artifacts", []):
                    img_bytes = base64.b64decode(artifact["base64"])
                    image = Image.open(io.BytesIO(img_bytes))
                    result_images.append(image)
            else:
                try:
                    error_detail = response.json()
                except Exception:
                    error_detail = response.text
                raise Exception(f"Stability AI SDXL API 에러 (HTTP {response.status_code}): {error_detail}")
    else:
        # 기존 v2beta 엔드포인트 (core / ultra / sd3)
        url = f"https://api.stability.ai/v2beta/stable-image/generate/{model}"
        headers = {"authorization": f"Bearer {api_key}", "accept": "image/*"}
        for i in range(number_of_images):
            files = {
                "prompt": (None, prompt.encode('utf-8')),
                "output_format": (None, output_format),
                "aspect_ratio": (None, aspect_ratio),
            }
            if model == "sd3":
                files["model"] = (None, "sd3-large")
            response = requests.post(url, headers=headers, files=files, timeout=45)
            if response.status_code == 200:
                image = Image.open(io.BytesIO(response.content))
                result_images.append(image)
            else:
                try:
                    error_detail = response.json()
                except Exception:
                    error_detail = response.text
                raise Exception(f"Stability AI API 에러 (HTTP {response.status_code}): {error_detail}")

    return result_images


def generate_fal_image(api_key, prompt, image_size, number_of_images, model="fal-ai/flux/schnell"):
    import fal_client
    os.environ["FAL_KEY"] = api_key
    result_images = []
    for i in range(number_of_images):
        result = fal_client.subscribe(
            model,
            arguments={
                "prompt": prompt,
                "image_size": image_size,   # ✅ 수정: aspect_ratio → image_size
                "enable_safety_checker": True
            },
        )
        if "images" in result and len(result["images"]) > 0:
            img_url = result["images"][0]["url"]
            img_res = requests.get(img_url, timeout=30)
            if img_res.status_code == 200:
                image = Image.open(io.BytesIO(img_res.content))
                result_images.append(image)
            else:
                raise Exception(f"Fal.ai 이미지 다운로드 실패 (HTTP {img_res.status_code})")
        else:
            raise Exception("Fal.ai API가 이미지를 반환하지 않았습니다.")
    return result_images


def generate_images_wrapper(provider, key, prompt, size_or_ar, num_images, model, quality_val, fal_image_size=None):
    """통합 이미지 생성 래퍼"""
    if provider == "Google Gemini (Imagen 3)":
        return generate_gemini_image(api_key=key, prompt=prompt, aspect_ratio=size_or_ar, number_of_images=num_images, model=model)
    elif provider == "OpenAI (DALL-E)":
        return generate_openai_image(api_key=key, prompt=prompt, size=size_or_ar, number_of_images=num_images, model=model, quality=quality_val)
    elif provider == "Stability AI":
        return generate_stability_image(api_key=key, prompt=prompt, aspect_ratio=size_or_ar, number_of_images=num_images, model=model)
    else:  # Fal.ai ✅ 수정: fal_image_size 별도 파라미터로 분리
        return generate_fal_image(api_key=key, prompt=prompt, image_size=fal_image_size or size_or_ar, number_of_images=num_images, model=model)


# ----------------------------------------------------
# 4. 세션 상태 초기화
# ----------------------------------------------------
if 'generating' not in st.session_state:
    st.session_state.generating = False
if 'generated_images_preview' not in st.session_state:
    st.session_state.generated_images_preview = []
if 'report_data' not in st.session_state:
    st.session_state.report_data = []
if 'zip_buffer' not in st.session_state:
    st.session_state.zip_buffer = None
if 'single_generated_images' not in st.session_state:
    st.session_state.single_generated_images = None
# ✅ 추가: 벌크 실행 시 prompts_list 세션 보존
if 'bulk_prompts' not in st.session_state:
    st.session_state.bulk_prompts = []


# ----------------------------------------------------
# 5. 헤더
# ----------------------------------------------------
total_generated = sum(1 for item in st.session_state.report_data if item.get('상태') == '성공')

st.markdown(f"""
<div class="cyber-header">
    <div class="header-title-container">
        <svg class="header-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
        </svg>
        <div class="header-logo">VOIDGEN</div>
    </div>
    <div class="header-slogan">Generate at the speed of thought</div>
    <div class="header-badge">GENERATED {total_generated}</div>
</div>
""", unsafe_allow_html=True)


# ----------------------------------------------------
# 6. 사이드바
# ----------------------------------------------------

# ✅ 사이드바 변수를 최상단에서 기본값으로 선언 (스코프 문제 방지)
api_provider = "Google Gemini (Imagen 3)"
api_key = ""
model_choice = "imagen-3.0-generate-002"
img_size = "1:1"
aspect_ratio = "1:1"
quality = None
fal_image_size = "square_hd"

with st.sidebar.expander("⚙ API & GENERATION", expanded=True):
    api_provider = st.selectbox(
        "API Provider",
        ["Google Gemini (Imagen 3)", "OpenAI (DALL-E)", "Stability AI", "Fal.ai"],
        index=0,
        key="api_provider"
    )
    api_key = st.text_input(
        "API Key",
        type="password",
        placeholder="Enter your API key",
        help="Paste your API key here.",
        key="api_key"
    )

    if api_provider == "Google Gemini (Imagen 3)":
        st.warning(
            "**Billing Required**\n\n"
            "Imagen 3 requires a Google AI Studio account with active billing. "
            "Free tier keys will return a 404 NOT_FOUND error."
        )
        if api_key:
            if st.button("Check Available Models"):
                try:
                    from google import genai
                    client = genai.Client(api_key=api_key)
                    models = list(client.models.list())
                    model_names = [m.name for m in models]
                    st.success("Models retrieved successfully!")
                    with st.expander("Available Models", expanded=True):
                        for name in sorted(model_names):
                            st.text(name)
                except Exception as list_err:
                    st.error(f"Failed to check models: {str(list_err)}")

    elif api_provider == "Fal.ai":
        st.info(
            "**Fal.ai Info**\n\n"
            "Fal.ai runs FLUX.1 models with extreme speed. "
            "A small free credit is provided on signup."
        )

with st.sidebar.expander("🎛 MODEL SETTINGS", expanded=False):
    if api_provider == "Google Gemini (Imagen 3)":
        model_choice = st.selectbox("모델 버전", ["imagen-3.0-generate-002"], index=0, key="gemini_model")
        aspect_ratio = st.selectbox("종횡비", ["1:1", "3:4", "4:3", "9:16", "16:9"], index=0, key="gemini_ar")
        img_size = aspect_ratio
        quality = None
        fal_image_size = None

    elif api_provider == "OpenAI (DALL-E)":
        model_choice = st.selectbox("모델 버전", ["dall-e-3", "dall-e-2"], index=0, key="openai_model")
        if model_choice == "dall-e-3":
            img_size = st.selectbox("이미지 해상도", ["1024x1024", "1792x1024", "1024x1792"], index=0, key="openai_size_3")
            quality = st.selectbox("품질", ["standard", "hd"], index=0, key="openai_q")
        else:
            img_size = st.selectbox("이미지 해상도", ["1024x1024", "512x512", "256x256"], index=0, key="openai_size_2")
            quality = None
        aspect_ratio = None
        fal_image_size = None

    elif api_provider == "Stability AI":
        model_choice = st.selectbox(
            "모델 버전",
            ["core", "ultra", "sd3", "sdxl-1.0"],
            index=0,
            key="stability_model",
            help="sdxl-1.0: 가장 저렴 (~$0.009/장) | core: 빠르고 안정적 ($0.03/장) | ultra: 최고품질 ($0.08/장)"
        )
        # SDXL은 일부 종횡비만 지원
        if model_choice == "sdxl-1.0":
            aspect_ratio = st.selectbox("종횡비", ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3"], index=0, key="stability_ar")
            st.info("💰 SDXL 1.0: 장당 약 $0.009 (6,500장 ≈ $58)")
        else:
            aspect_ratio = st.selectbox("종횡비", ["1:1", "16:9", "21:9", "2:3", "3:2", "4:5", "5:4", "9:16", "9:21"], index=0, key="stability_ar")
        img_size = aspect_ratio
        quality = None
        fal_image_size = None

    else:  # Fal.ai
        model_choice = st.selectbox("모델 버전", ["fal-ai/flux/schnell", "fal-ai/flux/dev", "fal-ai/flux/pro", "fal-ai/stable-diffusion-v3-medium"], index=0, key="fal_model")
        fal_image_size = st.selectbox("이미지 크기", ["square_hd", "square", "portrait_4_3", "portrait_16_9", "landscape_4_3", "landscape_16_9"], index=0, key="fal_size")
        img_size = fal_image_size
        aspect_ratio = None
        quality = None

with st.sidebar.expander("⚡ GENERATION RULES", expanded=False):
    num_images_per_prompt = st.slider("Images per Prompt", min_value=1, max_value=5, value=1, key="num_images")

    # ✅ DALL-E 3 n=1 제한 안내
    if api_provider == "OpenAI (DALL-E)" and st.session_state.get("openai_model") == "dall-e-3" and num_images_per_prompt > 1:
        st.info("💡 DALL-E 3는 요청당 1장씩 순차 생성합니다. 설정한 장수만큼 API를 반복 호출합니다.")

    delay_between_requests = st.number_input(
        "Request Delay (seconds)",
        min_value=0.0, max_value=10.0, value=1.0, step=0.5,
        help="Time to wait between requests to prevent rate limits.",
        key="delay"
    )
    max_retries = st.slider("Max Retries", min_value=0, max_value=3, value=1, key="retries")

with st.sidebar.expander("💾 LOCAL STORAGE", expanded=False):
    save_locally = st.checkbox("Auto-save images locally", value=True, key="save_loc")
    default_save_path = os.path.join(os.path.expanduser("~"), "Downloads", "Generated_Images")
    local_save_dir = st.text_input(
        "Local Directory Path",
        value=default_save_path,
        disabled=not save_locally,
        key="save_dir"
    )


# ----------------------------------------------------
# 7. 탭 레이아웃
# ----------------------------------------------------
tab1, tab2 = st.tabs(["⚡ SINGLE GENERATE", "🚀 BULK GENERATE"])

# ─────────────────────────────────────────────
# TAB 1: Single Generate
# ─────────────────────────────────────────────
with tab1:
    st.markdown('<div class="single-generate-container">', unsafe_allow_html=True)
    st.markdown("<div class='section-title'><span class='section-num'>01</span> ENTER PROMPT</div>", unsafe_allow_html=True)

    single_prompt = st.text_area(
        "Prompt Input",
        placeholder="Describe your image...",
        height=120,
        label_visibility="collapsed",
        key="single_prompt"
    )
    single_num_images = st.slider("Number of images", min_value=1, max_value=4, value=1, key="single_num_images")

    if not api_key:
        st.warning("PLEASE ENTER YOUR API KEY IN THE SIDEBAR.")

    single_generate_btn = st.button("GENERATE ✦", key="single_generate_btn", disabled=not api_key)

    if single_generate_btn and api_key and single_prompt.strip():
        st.session_state.single_generated_images = None
        loading_ph = st.empty()
        loading_ph.markdown("""
        <div class="loading-container">
            <div class="loading-logo">VOIDGEN</div>
            <div class="loading-text">Generating your image...</div>
        </div>
        """, unsafe_allow_html=True)
        try:
            imgs = generate_images_wrapper(
                provider=api_provider,
                key=api_key,
                prompt=single_prompt.strip(),
                size_or_ar=img_size,
                num_images=single_num_images,
                model=model_choice,
                quality_val=quality,
                fal_image_size=fal_image_size
            )
            st.session_state.single_generated_images = imgs
            loading_ph.empty()
            st.toast("🎨 Image generation completed!")
        except Exception as e:
            loading_ph.empty()
            st.error(f"❌ 이미지 생성 실패: {str(e)}")
            with st.expander("에러 상세 정보 (Traceback)"):
                st.code(traceback.format_exc())

    if st.session_state.single_generated_images:
        imgs = st.session_state.single_generated_images
        if len(imgs) == 1:
            img = imgs[0]
            b64 = pil_to_base64(img)
            fn = f"voidgen_{int(time.time())}.png"
            st.markdown(f"""
            <div class="image-preview-wrapper">
                <div class="image-card-container" style="max-width: 600px;">
                    <img class="img-preview" src="data:image/png;base64,{b64}" />
                    <a href="data:image/png;base64,{b64}" download="{fn}" class="download-overlay">
                        <svg class="overlay-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                            <polyline points="7 10 12 15 17 10"></polyline>
                            <line x1="12" y1="15" x2="12" y2="3"></line>
                        </svg>
                    </a>
                </div>
            </div>
            """, unsafe_allow_html=True)
            col_act1, col_act2 = st.columns(2)
            with col_act1:
                buffered = io.BytesIO()
                img.save(buffered, format="PNG")
                st.download_button(label="DOWNLOAD IMAGE", data=buffered.getvalue(), file_name=fn, mime="image/png", key="single_download")
            with col_act2:
                if st.button("GENERATE AGAIN", key="single_again_btn_1"):
                    st.session_state.single_generated_images = None
                    st.rerun()
        else:
            cards_html = ""
            for idx, img in enumerate(imgs):
                b64 = pil_to_base64(img)
                fn = f"voidgen_{int(time.time())}_{idx}.png"
                cards_html += f"""
                <div class="image-card-container">
                    <img class="img-preview" src="data:image/png;base64,{b64}" />
                    <a href="data:image/png;base64,{b64}" download="{fn}" class="download-overlay">
                        <svg class="overlay-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                            <polyline points="7 10 12 15 17 10"></polyline>
                            <line x1="12" y1="15" x2="12" y2="3"></line>
                        </svg>
                    </a>
                </div>"""
            st.markdown(f'<div class="image-grid-container">{cards_html}</div>', unsafe_allow_html=True)
            col_act1, col_act2 = st.columns(2)
            with col_act1:
                zip_mem = io.BytesIO()
                with zipfile.ZipFile(zip_mem, "w", zipfile.ZIP_DEFLATED) as zf:  # ✅ "a" → "w"
                    for idx, img in enumerate(imgs):
                        img_buf = io.BytesIO()
                        img.save(img_buf, format="PNG")
                        zf.writestr(f"voidgen_{idx+1}.png", img_buf.getvalue())
                st.download_button(label="DOWNLOAD ALL (ZIP)", data=zip_mem.getvalue(), file_name=f"voidgen_batch_{int(time.time())}.zip", mime="application/zip", key="single_download_zip")
            with col_act2:
                if st.button("GENERATE AGAIN", key="single_again_btn_multi"):
                    st.session_state.single_generated_images = None
                    st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────
# TAB 2: Bulk Generate
# ─────────────────────────────────────────────
with tab2:
    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("<div class='section-title'><span class='section-num'>01</span> UPLOAD PROMPTS</div>", unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Drop prompts file here", type=["txt", "csv", "xlsx"])

        prompts_list = []

        if uploaded_file is not None:
            file_ext = os.path.splitext(uploaded_file.name)[1].lower()
            try:
                if file_ext == ".txt":
                    bytes_data = uploaded_file.read()
                    text_content = bytes_data.decode("utf-8")
                    prompts_list = [line.strip() for line in text_content.split("\n") if line.strip()]
                    st.success(f"TXT file loaded: {len(prompts_list)} prompts detected")

                elif file_ext == ".csv":
                    df = pd.read_csv(uploaded_file)
                    st.dataframe(df.head(5), use_container_width=True)
                    selected_col = st.selectbox("Select Prompt Column", df.columns)
                    prompts_list = df[selected_col].dropna().astype(str).str.strip().tolist()
                    prompts_list = [p for p in prompts_list if p]
                    st.success(f"CSV file loaded: {len(prompts_list)} prompts selected")

                elif file_ext == ".xlsx":
                    df = pd.read_excel(uploaded_file)
                    st.dataframe(df.head(5), use_container_width=True)
                    selected_col = st.selectbox("Select Prompt Column", df.columns)
                    prompts_list = df[selected_col].dropna().astype(str).str.strip().tolist()
                    prompts_list = [p for p in prompts_list if p]
                    st.success(f"Excel file loaded: {len(prompts_list)} prompts selected")

            except Exception as e:
                st.error(f"Error reading file: {str(e)}")

        # ✅ 세션에 prompts 저장 (리런 후에도 유지)
        if prompts_list:
            st.session_state.bulk_prompts = prompts_list
            with st.expander("View Loaded Prompts List", expanded=True):
                st.write(prompts_list)
        elif st.session_state.bulk_prompts:
            prompts_list = st.session_state.bulk_prompts

    with col2:
        st.markdown("<div class='section-title'><span class='section-num'>02</span> CONTROL PANEL</div>", unsafe_allow_html=True)

        if not api_key:
            st.warning("PLEASE ENTER YOUR API KEY IN THE SIDEBAR.")
        elif not prompts_list:
            st.info("UPLOAD A PROMPT FILE TO ACTIVATE GENERATION.")

        btn_disabled = not (api_key and prompts_list) or st.session_state.generating

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            start_btn = st.button("GENERATE  ✦", disabled=btn_disabled, key="bulk_start_btn")
        with col_btn2:
            stop_btn = st.button("STOP GENERATION", disabled=not st.session_state.generating, key="bulk_stop_btn")
            if stop_btn:
                st.session_state.generating = False
                st.warning("STOP REQUESTED. SYSTEM WILL HALT AFTER THE CURRENT IMAGE.")

        # ✅ 수정: st.metric() 반환값 None 문제 → st.empty() 기반 플레이스홀더 사용
        metric_cols = st.columns(4)
        metric_success_ph = metric_cols[0].empty()
        metric_fail_ph    = metric_cols[1].empty()
        metric_total_ph   = metric_cols[2].empty()
        metric_prog_ph    = metric_cols[3].empty()

        metric_success_ph.metric("SUCCESS", 0)
        metric_fail_ph.metric("FAILED", 0)
        metric_total_ph.metric("TOTAL PROMPTS", len(prompts_list))
        metric_prog_ph.metric("PROGRESS", "0.0%")

        progress_bar = st.progress(0.0)
        status_text  = st.empty()

    # ✅ 수정: start_btn + generating을 하나의 블록으로 통합
    if start_btn and api_key and prompts_list:
        st.session_state.generating = True
        st.session_state.generated_images_preview = []
        st.session_state.report_data = []
        st.session_state.zip_buffer = None

        if save_locally:
            try:
                os.makedirs(local_save_dir, exist_ok=True)
                st.toast(f"📁 로컬 저장소 생성: {local_save_dir}")
            except Exception as e:
                st.error(f"로컬 저장 폴더 생성 실패: {str(e)}")
                st.session_state.generating = False

        if st.session_state.generating:
            zip_mem_buffer = io.BytesIO()
            success_count = 0
            fail_count = 0
            total_prompts = len(prompts_list)

            with zipfile.ZipFile(zip_mem_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:  # ✅ "a" → "w"

                for idx, prompt in enumerate(prompts_list):
                    if not st.session_state.generating:
                        status_text.warning("🛑 사용자에 의해 대량 생성이 중지되었습니다.")
                        break

                    prompt_idx = idx + 1
                    status_text.text(f"⏳ ({prompt_idx}/{total_prompts}) 생성 중: '{prompt[:40]}...'")

                    images = []
                    err_msg = ""
                    retry_count = 0

                    while retry_count <= max_retries:
                        try:
                            images = generate_images_wrapper(
                                provider=api_provider,
                                key=api_key,
                                prompt=prompt,
                                size_or_ar=img_size,
                                num_images=num_images_per_prompt,
                                model=model_choice,
                                quality_val=quality,
                                fal_image_size=fal_image_size  # ✅ Fal.ai 파라미터 수정
                            )
                            err_msg = ""
                            break
                        except Exception as e:
                            retry_count += 1
                            err_msg = f"에러 발생: {str(e)}"
                            if retry_count <= max_retries:
                                status_text.warning(f"⚠️ {retry_count}회차 재시도 중... {str(e)}")
                                time.sleep(2.0)
                            else:
                                st.error(f"❌ {prompt_idx}번 프롬프트 최종 실패: {str(e)}")
                                with st.expander("에러 상세 정보 (Traceback)"):
                                    st.code(traceback.format_exc())

                    if images:
                        success_count += 1
                        for sub_idx, img in enumerate(images):
                            file_name = sanitize_filename(prompt, prompt_idx, sub_idx) + ".png"
                            img_byte_arr = io.BytesIO()
                            img.save(img_byte_arr, format='PNG')
                            img_bytes = img_byte_arr.getvalue()
                            zip_file.writestr(file_name, img_bytes)

                            if save_locally:
                                try:
                                    full_path = os.path.join(local_save_dir, file_name)
                                    img.save(full_path)
                                except Exception as save_err:
                                    st.warning(f"로컬 파일 저장 실패: {str(save_err)}")

                            st.session_state.generated_images_preview.insert(0, (prompt, img))
                            if len(st.session_state.generated_images_preview) > 12:
                                st.session_state.generated_images_preview.pop()

                        st.session_state.report_data.append({
                            "번호": prompt_idx, "프롬프트": prompt, "상태": "성공",
                            "저장파일명": f"{sanitize_filename(prompt, prompt_idx, 0)}.png 외 {len(images)-1}개" if len(images) > 1 else f"{sanitize_filename(prompt, prompt_idx, 0)}.png",
                            "에러메시지": ""
                        })
                    else:
                        fail_count += 1
                        st.session_state.report_data.append({
                            "번호": prompt_idx, "프롬프트": prompt, "상태": "실패",
                            "저장파일명": "", "에러메시지": err_msg
                        })

                    # ✅ 수정: st.empty() 플레이스홀더로 실시간 메트릭 업데이트
                    metric_success_ph.metric("SUCCESS", success_count)
                    metric_fail_ph.metric("FAILED", fail_count)
                    prog_val = float(prompt_idx) / total_prompts
                    metric_prog_ph.metric("PROGRESS", f"{prog_val * 100:.1f}%")
                    progress_bar.progress(prog_val)

                    if prompt_idx < total_prompts:
                        time.sleep(delay_between_requests)

            st.session_state.generating = False
            status_text.success("✅ ALL GENERATION PROCESSES COMPLETED SUCCESSFULLY!")
            st.session_state.zip_buffer = zip_mem_buffer.getvalue()

    # ─── 다운로드 & 리포트 ───
    st.markdown("---")
    st.markdown("<div class='section-title'><span class='section-num'>03</span> DOWNLOAD & REPORT</div>", unsafe_allow_html=True)

    report_df = pd.DataFrame(st.session_state.report_data)
    col_dl1, col_dl2 = st.columns(2)

    with col_dl1:
        if st.session_state.zip_buffer:
            st.download_button(
                label="DOWNLOAD ALL GENERATED IMAGES (ZIP)",
                data=st.session_state.zip_buffer,
                file_name="generated_images.zip",
                mime="application/zip",
                key="bulk_zip_download"
            )
        else:
            st.button("DOWNLOAD ALL GENERATED IMAGES (ZIP)", disabled=True, help="Activates after generation starts.", key="bulk_zip_disabled")

    with col_dl2:
        if not report_df.empty:
            csv_buffer = io.StringIO()
            report_df.to_csv(csv_buffer, index=False, encoding="utf-8-sig")
            st.download_button(
                label="DOWNLOAD GENERATION REPORT (CSV)",
                data=csv_buffer.getvalue(),
                file_name="generation_report.csv",
                mime="text/csv",
                key="bulk_csv_download"
            )
        else:
            st.button("DOWNLOAD GENERATION REPORT (CSV)", disabled=True, help="No generation report exists yet.", key="bulk_csv_disabled")

    if not report_df.empty:
        with st.expander("View Full Generation Report Details", expanded=False):
            st.dataframe(report_df, use_container_width=True)

    # ─── 실시간 이미지 프리뷰 ───
    if st.session_state.generated_images_preview:
        st.markdown("---")
        st.markdown("<div class='section-title'><span class='section-num'>04</span> LIVE FEED</div>", unsafe_allow_html=True)
        preview_cols = st.columns(4)
        for idx, (prmt, img) in enumerate(st.session_state.generated_images_preview):
            col_idx = idx % 4
            with preview_cols[col_idx]:
                st.image(img, caption=f"{prmt[:50]}...", use_container_width=True)
