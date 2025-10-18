# handler.py
import os
import torch
import uuid
import imageio
from pathlib import Path
from torchvision.utils import save_image

import runpod
from runpod.serverless.utils import rp_upload

# --- Model එක Load කිරීම (එක් වරක් පමණි) ---
from opensora.models import LatteT2V
from opensora.utils.inference import sample

print("🚀 Loading Open-Sora v1.3 model into GPU...")
model = LatteT2V.from_pretrained(
    "hpcai-tech/Open-Sora-v1.3-224x224-t5",
    torch_dtype=torch.float16
).to("cuda")
model.eval()
print("✅ Model v1.3 loaded successfully!")

# --- වීඩියෝව හදන ප්‍රධාන Function එක ---
def generate_srinova_video(job):
    job_input = job["input"]
    
    # --- Bouncer (API Key Check) ---
    submitted_key = job_input.get("api_key")
    correct_api_key = os.environ.get("SRINOVA_API_KEY", "default-key-if-not-set")
    
    if submitted_key != correct_api_key:
        return {"error": "Invalid API Key"}
        
    prompt = job_input.get("prompt")
    if not prompt:
        return {"error": "Prompt is missing"}

    print(f"🎬 Generating video for prompt: '{prompt}'")
    
    # වීඩියෝව ජනනය කිරීම
    video_frames = sample(model, text_prompt=prompt, num_frames=16, resolution=224)
    
    # වීඩියෝව තාවකාලික file එකකට save කිරීම
    temp_filename = f"{uuid.uuid4()}.mp4"
    temp_filepath = Path(f"/tmp/{temp_filename}")
    
    temp_img_dir = Path(f"/tmp/{uuid.uuid4()}")
    temp_img_dir.mkdir(parents=True, exist_ok=True)
    
    for i, frame in enumerate(video_frames):
        save_image(frame, temp_img_dir / f"{i:04d}.png", normalize=True, value_range=(-1, 1))
    
    with imageio.get_writer(temp_filepath, fps=8) as writer:
        for i in range(len(video_frames)):
            writer.append_data(imageio.imread(temp_img_dir / f"{i:04d}.png"))
    
    # --- Runpod එකේ ආරක්ෂිත storage එකට Upload කිරීම ---
    uploaded_file = rp_upload.upload_file_to_bucket(
        file_name=temp_filename, file_location=str(temp_filepath)
    )
    
    print(f"✅ Video uploaded: {uploaded_file}")
    
    return {
        "video_url": uploaded_file["url"],
        "message": "Video generated successfully!"
    }

# Runpod serverless එක පණගැන්වීම
runpod.serverless.start({"handler": generate_srinova_video})
