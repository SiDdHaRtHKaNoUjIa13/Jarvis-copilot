# import asyncio 
# from random import randint 
# from PIL import Image
# import requests
# from dotenv import get_key
# import os
# from time import sleep 

# def open_images(prompt):
#     folder_path = r"Data"
#     prompt = prompt.replace(" ","_")

#     Files = [f"{prompt}{i}.jpg" for i in range(1,5)]

#     for jpg_file in Files:
#         image_path = os.path.join(folder_path,jpg_file)

#         try:
#             img = Image.open(image_path)
#             print(f"Opening image: {image_path}")
#             img.show()
#             sleep(1)
#             # pause 1 second before showing nect image 
#         except IOError:
#             print(f"Unable to open{ image_path}")

# API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
# headers = {"Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}"}


# async def query(payload):
#     response = await asyncio.to_thread(requests.post,API_URL,headers= headers,json =payload )
#     return response.content

# async def generate_images(prompt:str):
#     tasks =[]
#     for _ in range(4):
#         payload = {

#             "inputs": f"{prompt}, quality=4k, sharpness=maximum, Ultra High details, high resolution, seed={randint(0,1000000)}",
#         }
#         task = asyncio.create_task(query(payload))
#         tasks.append(task)

#     # wait for all tasks to complete 

#     image_bytes_list = await asyncio.gather(*tasks)

#     for i , image_bytes in enumerate(image_bytes_list):
#         with open(fr"Data\{prompt.replace(' ','_')}{i+1}.jpg","wb")as f:
#             f.write(image_bytes)

# # wrapper function to generate and open image 

# def GenerateImages(prompt:str):
#     asyncio.run(generate_images(prompt))
#     open_images(prompt)

# while True:
#     try:
#         with open(r"Frontend\Files\ImageGeneration.data","r") as f:
#             Data: str = f.read()

#         Prompt,Status = Data.split(",")

#         # if the statu incdicates the image generation request 
#         if Status =="True":
#             print("Generating Images....")
#             ImageStatus = GenerateImages(prompt=Prompt)

#             # reset the status in teh file after generating images 
#             with open(r"Frontend\Files\ImageGeneration.data", "w") as f:
#                 f.write("False, False")
#                 break
#         else:
#             sleep(1)  
#     except:
#         pass


import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep
import base64
import json

API_URL = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"

# Set API URL and headers
STABILITY_API_KEY = get_key(".env", "StabilityAPIKey")
headers = {
    "Authorization": f"Bearer {STABILITY_API_KEY}",
    "Accept": "application/json",
    "Content-Type": "application/json",
}

# headers = {"Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}"}

# Ensure the Data folder exists
if not os.path.exists("Data"):
    os.makedirs("Data")

def open_images(prompt):
    folder_path = r"Data"
    prompt = prompt.replace(" ", "_")
    files = [f"{prompt}{i}.jpg" for i in range(1, 5)]

    for jpg_file in files:
        image_path = os.path.join(folder_path, jpg_file)

        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1)

        except IOError:
            print(f"Unable to open {image_path}. Ensure the image file exists and is valid.")

async def query(payload):
    try:
        response = await asyncio.to_thread(
            requests.post, API_URL, headers=headers, json=payload
        )
        response.raise_for_status()
        return response.json()  # Stability.ai returns JSON
    except requests.exceptions.RequestException as e:
        print(f"Error querying Stability API: {e}")
        if response is not None:
            print("Response text:", response.text)  # 👈 Debug API error details
        return None

async def generate_images(prompt: str):
    tasks = []
    for i in range(4):
        seed = randint(0, 1000000)
        payload = {
        "text_prompts": [{"text": prompt}],
        "cfg_scale": 7,
        "height": 1024,   # ✅ valid size
        "width": 1024,    # ✅ valid size
        "samples": 1,
        "steps": 30,
        "seed": seed
}
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    responses = await asyncio.gather(*tasks)

    for i, response_json in enumerate(responses):
        if response_json and "artifacts" in response_json:
            try:
                image_base64 = response_json["artifacts"][0]["base64"]
                image_bytes = base64.b64decode(image_base64)

                file_path = fr"Data\{prompt.replace(' ', '_')}{i + 1}.jpg"
                with open(file_path, "wb") as f:
                    f.write(image_bytes)
                print(f"Saved {file_path}")
            except Exception as e:
                print(f"Error saving image {i + 1}: {e}")
        else:
            print(f"Unexpected response: {response_json}")

def GenerateImages(prompt: str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)

# Main execution loop
while True:
    try:
        with open(r"Frontend\Files\ImageGeneration.data", "r") as f:
            data = str(f.read())

        prompt, status = data.split(",")
        status = status.strip()

        if status.lower() == "true":
            print("Generating Images...")
            GenerateImages(prompt=prompt)

            with open(r"Frontend\Files\ImageGeneration.data", "w") as f:
                f.write("False, False")
            break
        else:
            sleep(1)

    except :
        pass