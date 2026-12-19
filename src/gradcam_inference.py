import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models, transforms
from PIL import Image
import numpy as np
import cv2

# --- Setup ---
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

class_names = ['Apple___Apple_scab', 'Apple___Black_rot', 'Apple___Cedar_apple_rust', 'Apple___healthy',
    'Blueberry___healthy', 'Cherry_(including_sour)___Powdery_mildew', 'Cherry_(including_sour)___healthy',
    'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot', 'Corn_(maize)___Common_rust_',
    'Corn_(maize)___Northern_Leaf_Blight', 'Corn_(maize)___healthy', 'Grape___Black_rot',
    'Grape___Esca_(Black_Measles)', 'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)', 'Grape___healthy',
    'Orange___Haunglongbing_(Citrus_greening)', 'Peach___Bacterial_spot', 'Peach___healthy',
    'Pepper,_bell___Bacterial_spot', 'Pepper,_bell___healthy', 'Potato___Early_blight',
    'Potato___Late_blight', 'Potato___healthy', 'Raspberry___healthy', 'Soybean___healthy',
    'Squash___Powdery_mildew', 'Strawberry___Leaf_scorch', 'Strawberry___healthy',
    'Tomato___Bacterial_spot', 'Tomato___Early_blight', 'Tomato___Late_blight', 'Tomato___Leaf_Mold',
    'Tomato___Septoria_leaf_spot', 'Tomato___Spider_mites Two-spotted_spider_mite', 'Tomato___Target_Spot',
    'Tomato___Tomato_Yellow_Leaf_Curl_Virus', 'Tomato___Tomato_mosaic_virus', 'Tomato___healthy']

num_classes = len(class_names)

# --- Rebuild model ---
model = models.resnet18(weights=None)
model.fc = nn.Linear(model.fc.in_features, num_classes)
model.load_state_dict(torch.load("crop_disease_model.pth", map_location=device))
model = model.to(device)
model.eval()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# --- Grad-CAM hook setup ---
gradients = None
activations = None

def backward_hook(module, grad_input, grad_output):
    global gradients
    gradients = grad_output[0]

def forward_hook(module, input, output):
    global activations
    activations = output

# Hook the last conv layer of ResNet18
target_layer = model.layer4[-1]
target_layer.register_forward_hook(forward_hook)
target_layer.register_full_backward_hook(backward_hook)


def predict_with_gradcam(image_path, save_path="gradcam_output.jpg"):
    image = Image.open(image_path).convert("RGB")
    input_tensor = transform(image).unsqueeze(0).to(device)
    input_tensor.requires_grad_()

    # Forward pass
    outputs = model(input_tensor)
    probabilities = torch.softmax(outputs, dim=1)
    confidence, predicted_idx = torch.max(probabilities, 1)
    predicted_class = class_names[predicted_idx.item()]
    confidence_score = confidence.item() * 100

    # Backward pass on the predicted class score
    model.zero_grad()
    class_score = outputs[0, predicted_idx]
    class_score.backward()

    # Global-average-pool the gradients -> channel importance weights
    pooled_gradients = torch.mean(gradients, dim=[0, 2, 3])

    # Weight the activation channels by importance
    weighted_activations = activations[0]
    for i in range(weighted_activations.shape[0]):
        weighted_activations[i, :, :] *= pooled_gradients[i]

    # Average across channels -> raw heatmap
    heatmap = torch.mean(weighted_activations, dim=0).detach().cpu().numpy()
    heatmap = np.maximum(heatmap, 0)  # ReLU
    heatmap /= (np.max(heatmap) + 1e-8)  # normalize 0-1

    # Resize heatmap to original image size and overlay
    orig_img = np.array(image.resize((224, 224)))
    heatmap_resized = cv2.resize(heatmap, (224, 224))
    heatmap_colored = cv2.applyColorMap(np.uint8(255 * heatmap_resized), cv2.COLORMAP_JET)
    heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)

    overlay = np.uint8(0.5 * orig_img + 0.5 * heatmap_colored)
    Image.fromarray(overlay).save(save_path)

    return predicted_class, confidence_score, save_path


if __name__ == "__main__":
    test_image = "C:/Users/hp/crop-disease-detection/data/PlantVillage/Tomato___Early_blight/0012b9d2-2130-4a06-a834-b1f3af34f57e___RS_Erly.B 8389.JPG"
    disease, conf, saved_path = predict_with_gradcam(test_image, save_path="gradcam_output3.jpg")
    print(f"Predicted: {disease} ({conf:.2f}% confidence)")
    print(f"Grad-CAM overlay saved to: {saved_path}")