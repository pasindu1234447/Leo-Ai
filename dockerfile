# Dockerfile
# NVIDIA සමාගමේ නිල CUDA image එක base එක ලෙස ගන්නවා
FROM nvidia/cuda:12.1.1-devel-ubuntu22.04

# වැඩ කරන Directory එක සකස් කිරීම
WORKDIR /app

# අවශ්‍ය System Libraries
RUN apt-get update && apt-get install -y python3.11 python3-pip git

# Python Libraries Install කිරීම සඳහා requirements file එක copy කිරීම
COPY requirements.txt .

# අවශ්‍ය සියලුම Python Libraries එකවර install කිරීම
RUN pip3 install --no-cache-dir -r requirements.txt

# අපේ Application Code එක Copy කිරීම
COPY . .

# Container එක පණගැන්වීමේදී run විය යුතු command එක
# Runpod Serverless එකට අවශ්‍ය port 8000 වේ
CMD ["python3", "-m", "runpod.serverless"]
