import requests
import time
import webbrowser

headers = {"apikey": "1GknAs4ZzddHOa5Rik0spA"}

response = requests.post(
    "https://stablehorde.net/api/v2/generate/async",
    json={
        "prompt": "Create an image of a kid playing in garden",
        "params": {
            "steps": 30,
            "cfg_scale": 7,
            "sampler_name": "k_lms",
            "width": 1024,
            "height": 1024,
            "seed": "-1",
        },
        "nsfw": False,
    },
    headers=headers,
)


response_data = response.json()
print("Response:", response_data)

# if response.status_code != 200 or "id" not in response_data:
#     print("Error submitting job:", response_data)
#     exit(1)

job_id = response_data["id"]
print("Job submitted, waiting for completion...")

import time
import webbrowser

while True:
    check = requests.get(f"https://stablehorde.net/api/v2/generate/status/{job_id}")
    status = check.json()
    if status.get("done", False):
        image_url = status.get("generations", [{}])[0].get("img")
        if image_url:
            print("Image URL:", image_url)
            webbrowser.open(image_url)
            break
        else:
            print("No image URL found in response.")
            break
    print("Waiting for image generation...")
    time.sleep(5)
