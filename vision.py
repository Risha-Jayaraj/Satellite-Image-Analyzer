from PIL import Image
import torch
from transformers import CLIPProcessor, CLIPModel
import numpy as np

# Load CLIP once
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")

labels = ["farmland", "urban area", "forest", "water body", "desert"]

def classify_scene(image):
    inputs = processor(text=labels, images=image, return_tensors="pt", padding=True)
    outputs = model(**inputs)
    
    probs = outputs.logits_per_image.softmax(dim=1).detach().numpy()[0]
    
    result = {label: round(float(prob)*100, 2) for label, prob in zip(labels, probs)}   
     
    best_label = max(result, key=result.get)
    confidence = round(result[best_label]*100, 2)
    
    return best_label, confidence, result


def vegetation_score(image):
    img = np.array(image)
    green = img[:,:,1].mean()
    red = img[:,:,0].mean()
    
    return round((green - red) / (green + red + 1e-5), 3)


def cloud_score(image):
    img = np.array(image)
    
    # white pixels approx = clouds
    white_pixels = np.sum((img[:,:,0] > 200) & (img[:,:,1] > 200) & (img[:,:,2] > 200))
    total_pixels = img.shape[0] * img.shape[1]
    
    return round((white_pixels / total_pixels) * 100, 2)


def analyze_image(image):
    scene, confidence, breakdown = classify_scene(image)
    veg = vegetation_score(image)
    clouds = cloud_score(image)
    
    return {
        "scene": scene,
        "confidence": confidence,
        "breakdown": breakdown,
        "vegetation": veg,
        "clouds": clouds
    }