from time import time

from django.conf import settings

from django.shortcuts import render
import requests
from PIL import Image  # Lets you work with images...
from io import BytesIO #  acts like a file stored in memory (so you don’t need to save the image to disk).
import base64  # for converting the image bytes into a base64 string...

# Create your views here.


API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": f"Bearer {settings.HF_TOKEN}"}

def generate_image(prompt):

    for _ in range(3):
        response = requests.post(
            API_URL ,
            headers = headers ,
            json={"inputs" : prompt}
        )

        content_type = response.headers.get("content-type")

        if content_type and "image" in content_type:
            try:
                image = Image.open(BytesIO(response.content))

                buffer = BytesIO()
                image.save(buffer , format="PNG")
                
                return base64.b64encode(buffer.getvalue()).decode()
            
            except:
                return None
            
        # If json error...
        else:
            try:
                error_msg = response.json()
                print("API ERROR : " , error_msg)

                if "loading" in str(error_msg).lower():
                    time.time(5)
                    continue

            except:
                print("Unknown Error")
            
            return None
        
        return None


def home(request):
    image = None
    error =  None

    if request.method == "POST":
        prompt = request.POST.get("prompt")

        full_prompt = prompt + ", children's book illustration , anime style"

        image = generate_image(full_prompt)

        if image is None:
            error = "Image generation problem ! Not your fault budd , its me!"

    return render(request , "home.html" ,
                  {"image" : image, 
                   "error" : error,
                   }
                )

