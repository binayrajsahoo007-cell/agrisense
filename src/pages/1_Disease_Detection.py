import os
import numpy as np
import cv2
import requests
import torch
import torch.nn as nn
import streamlit as st
from torchvision import models, transforms
from PIL import Image
from transformers import CLIPModel, CLIPProcessor
from streamlit_js_eval import get_geolocation
from scan_history import save_scan

st.set_page_config(page_title="AgriSense", page_icon="🌿", layout="wide")
from theme import apply_theme
from i18n import t, language_selector, get_lang, register, auto
from remedies import parse_label
from remedies_i18n import CROPS, CONDS
from auth import require_login, save_history

apply_theme()
language_selector()
require_login()

# ------------------------------------------------------------ translations for this page
register({
    "en": {
        "dd_title": "AgriSense — Crop Disease Detector",
        "dd_intro": "Upload a leaf photo to detect disease and see what the model focused on.",
        "dd_input": "Choose input method:",
        "dd_opt_upload": "Upload a photo",
        "dd_opt_camera": "Use camera",
        "dd_upload": "Upload a leaf image",
        "dd_camera": "Take a photo of the leaf",
        "dd_loc_head": "Field location & weather",
        "dd_manual": "Enter farm location manually",
        "dd_place_in": "Village / city name",
        "dd_not_found": "Location not found. Try a nearby town name.",
        "dd_allow": "Please allow location access in your browser, or tick the box above to type your location.",
        "dd_here": "Your current location ({lat}, {lon})",
        "dd_temp": "Temperature",
        "dd_rain": "Rain now",
        "dd_cond": "Disease conditions: {c}",
        "dd_wf_high": "Warm & humid / rainy (favours disease)",
        "dd_wf_norm": "Normal",
        "dd_wf_low": "Hot & dry (slows disease)",
        "dd_wx_fail": "Couldn't fetch live weather. Using normal conditions.",
        "dd_uploaded": "Uploaded Image",
        "dd_not_leaf": "This doesn't look like a plant leaf (leaf score: {p}%). Please upload a clear photo of a single leaf.",
        "dd_enhanced": "Image was automatically enhanced to improve clarity.",
        "dd_dark": "Image is still too dark even after enhancement (brightness: {v}). Please retake in better lighting.",
        "dd_bright": "Image is too bright/overexposed (brightness: {v}). Please retake with less glare or direct light.",
        "dd_blur": "Image is still too blurry even after enhancement (sharpness score: {v}). Please retake with a steadier hand.",
        "dd_analyzing": "Analyzing...",
        "dd_heatmap": "Grad-CAM Heatmap",
        "dd_result": "Result",
        "dd_pred": "Predicted Disease: {d}",
        "dd_conf": "Confidence: {c}%",
        "dd_possible": "Possible Disease: {d} (uncertain)",
        "dd_conf_low": "Confidence: {c}% — consider retaking a clearer photo for a more reliable result.",
        "dd_unable": "Unable to confidently identify this leaf or disease. This may not be a recognized leaf type, or the image quality is affecting results. Please retake the photo with a clear, well-lit, single-leaf image.",
        "dd_severity": "Severity",
        "dd_affected": "Affected leaf area",
        "dd_sev_level": "Severity: {l}",
        "dd_lvl_mild": "Mild",
        "dd_lvl_mod": "Moderate",
        "dd_lvl_sev": "Severe",
        "dd_aff_img": "Affected area (red)",
        "dd_prog": "Progression Estimate",
        "dd_all_aff": "The whole leaf is already affected.",
        "dd_prog_msg": "🍂 About **{s}%** of this leaf is damaged. The remaining **{r}%** could be affected in roughly **{a}–{b} days** if left untreated.",
        "dd_prog_note": "Estimate only. Actual spread depends on weather, plant variety, and treatment.",
    },
    "hi": {
        "dd_title": "AgriSense — फसल रोग पहचान",
        "dd_intro": "रोग पहचानने के लिए पत्ती की फोटो अपलोड करें और देखें कि मॉडल ने किस हिस्से पर ध्यान दिया।",
        "dd_input": "इनपुट का तरीका चुनें:",
        "dd_opt_upload": "फोटो अपलोड करें",
        "dd_opt_camera": "कैमरा इस्तेमाल करें",
        "dd_upload": "पत्ती की तस्वीर अपलोड करें",
        "dd_camera": "पत्ती की फोटो खींचें",
        "dd_loc_head": "खेत का स्थान और मौसम",
        "dd_manual": "खेत का स्थान खुद लिखें",
        "dd_place_in": "गाँव / शहर का नाम",
        "dd_not_found": "स्थान नहीं मिला। किसी नज़दीकी शहर का नाम आज़माएँ।",
        "dd_allow": "कृपया ब्राउज़र में लोकेशन की अनुमति दें, या ऊपर का बॉक्स चुनकर अपना स्थान खुद लिखें।",
        "dd_here": "आपका वर्तमान स्थान ({lat}, {lon})",
        "dd_temp": "तापमान",
        "dd_rain": "अभी बारिश",
        "dd_cond": "रोग के लिए परिस्थिति: {c}",
        "dd_wf_high": "गर्म और उमस भरा / बारिश (रोग के लिए अनुकूल)",
        "dd_wf_norm": "सामान्य",
        "dd_wf_low": "गर्म और सूखा (रोग धीमा)",
        "dd_wx_fail": "लाइव मौसम नहीं मिल सका। सामान्य परिस्थितियाँ मानी जा रही हैं।",
        "dd_uploaded": "अपलोड की गई तस्वीर",
        "dd_not_leaf": "यह पौधे की पत्ती जैसी नहीं दिखती (पत्ती स्कोर: {p}%)। कृपया एक पत्ती की साफ़ फोटो अपलोड करें।",
        "dd_enhanced": "स्पष्टता बढ़ाने के लिए तस्वीर अपने आप सुधारी गई।",
        "dd_dark": "सुधार के बाद भी तस्वीर बहुत अंधेरी है (चमक: {v})। कृपया बेहतर रोशनी में दोबारा खींचें।",
        "dd_bright": "तस्वीर बहुत ज़्यादा चमकीली है (चमक: {v})। कृपया चमक या सीधी धूप से बचकर दोबारा खींचें।",
        "dd_blur": "सुधार के बाद भी तस्वीर धुंधली है (स्पष्टता स्कोर: {v})। कृपया हाथ स्थिर रखकर दोबारा खींचें।",
        "dd_analyzing": "विश्लेषण हो रहा है...",
        "dd_heatmap": "ग्रैड-कैम हीटमैप",
        "dd_result": "परिणाम",
        "dd_pred": "पहचाना गया रोग: {d}",
        "dd_conf": "विश्वसनीयता: {c}%",
        "dd_possible": "संभावित रोग: {d} (अनिश्चित)",
        "dd_conf_low": "विश्वसनीयता: {c}% — अधिक भरोसेमंद परिणाम के लिए साफ़ फोटो दोबारा खींचें।",
        "dd_unable": "इस पत्ती या रोग की भरोसेमंद पहचान नहीं हो सकी। हो सकता है यह पत्ती का प्रकार मॉडल में न हो, या तस्वीर की गुणवत्ता असर डाल रही हो। कृपया साफ़, अच्छी रोशनी वाली, एक पत्ती की फोटो दोबारा खींचें।",
        "dd_severity": "गंभीरता",
        "dd_affected": "प्रभावित पत्ती क्षेत्र",
        "dd_sev_level": "गंभीरता: {l}",
        "dd_lvl_mild": "हल्की",
        "dd_lvl_mod": "मध्यम",
        "dd_lvl_sev": "गंभीर",
        "dd_aff_img": "प्रभावित हिस्सा (लाल)",
        "dd_prog": "फैलाव का अनुमान",
        "dd_all_aff": "पूरी पत्ती पहले ही प्रभावित हो चुकी है।",
        "dd_prog_msg": "🍂 इस पत्ती का लगभग **{s}%** हिस्सा खराब हो चुका है। इलाज न करने पर बाकी **{r}%** लगभग **{a}–{b} दिनों** में प्रभावित हो सकता है।",
        "dd_prog_note": "यह केवल अनुमान है। असली फैलाव मौसम, पौधे की किस्म और इलाज पर निर्भर करता है।",
    },
    "or": {
        "dd_title": "AgriSense — ଫସଲ ରୋଗ ଚିହ୍ନଟ",
        "dd_intro": "ରୋଗ ଚିହ୍ନଟ ପାଇଁ ପତ୍ରର ଫଟୋ ଅପଲୋଡ୍ କରନ୍ତୁ ଏବଂ ମଡେଲ୍ କେଉଁ ଅଂଶ ଉପରେ ଧ୍ୟାନ ଦେଲା ଦେଖନ୍ତୁ।",
        "dd_input": "ଇନପୁଟ୍ ଉପାୟ ବାଛନ୍ତୁ:",
        "dd_opt_upload": "ଫଟୋ ଅପଲୋଡ୍ କରନ୍ତୁ",
        "dd_opt_camera": "କ୍ୟାମେରା ବ୍ୟବହାର କରନ୍ତୁ",
        "dd_upload": "ପତ୍ରର ଛବି ଅପଲୋଡ୍ କରନ୍ତୁ",
        "dd_camera": "ପତ୍ରର ଫଟୋ ଉଠାନ୍ତୁ",
        "dd_loc_head": "ଚାଷଜମିର ସ୍ଥାନ ଓ ପାଣିପାଗ",
        "dd_manual": "ଚାଷଜମିର ସ୍ଥାନ ନିଜେ ଲେଖନ୍ତୁ",
        "dd_place_in": "ଗାଁ / ସହରର ନାମ",
        "dd_not_found": "ସ୍ଥାନ ମିଳିଲା ନାହିଁ। ପାଖ ସହରର ନାମ ଚେଷ୍ଟା କରନ୍ତୁ।",
        "dd_allow": "ଦୟାକରି ବ୍ରାଉଜରରେ ଲୋକେସନ୍ ଅନୁମତି ଦିଅନ୍ତୁ, କିମ୍ବା ଉପରେ ଥିବା ବାକ୍ସ ଚୟନ କରି ନିଜ ସ୍ଥାନ ଲେଖନ୍ତୁ।",
        "dd_here": "ଆପଣଙ୍କ ବର୍ତ୍ତମାନ ସ୍ଥାନ ({lat}, {lon})",
        "dd_temp": "ତାପମାତ୍ରା",
        "dd_rain": "ବର୍ତ୍ତମାନ ବର୍ଷା",
        "dd_cond": "ରୋଗ ପାଇଁ ପରିସ୍ଥିତି: {c}",
        "dd_wf_high": "ଗରମ ଓ ଆର୍ଦ୍ର / ବର୍ଷା (ରୋଗ ପାଇଁ ଅନୁକୂଳ)",
        "dd_wf_norm": "ସାଧାରଣ",
        "dd_wf_low": "ଗରମ ଓ ଶୁଖିଲା (ରୋଗ ଧୀର)",
        "dd_wx_fail": "ଲାଇଭ୍ ପାଣିପାଗ ମିଳିପାରିଲା ନାହିଁ। ସାଧାରଣ ପରିସ୍ଥିତି ଧରାଯାଉଛି।",
        "dd_uploaded": "ଅପଲୋଡ୍ ହୋଇଥିବା ଛବି",
        "dd_not_leaf": "ଏହା ଗଛର ପତ୍ର ପରି ଦେଖାଯାଉନାହିଁ (ପତ୍ର ସ୍କୋର: {p}%)। ଦୟାକରି ଗୋଟିଏ ପତ୍ରର ସ୍ପଷ୍ଟ ଫଟୋ ଅପଲୋଡ୍ କରନ୍ତୁ।",
        "dd_enhanced": "ସ୍ପଷ୍ଟତା ବଢ଼ାଇବା ପାଇଁ ଛବି ସ୍ୱୟଂଚାଳିତ ଭାବେ ଉନ୍ନତ କରାଯାଇଛି।",
        "dd_dark": "ଉନ୍ନତି ପରେ ମଧ୍ୟ ଛବି ବହୁତ ଅନ୍ଧାର (ଉଜ୍ଜ୍ୱଳତା: {v})। ଭଲ ଆଲୋକରେ ପୁଣି ଉଠାନ୍ତୁ।",
        "dd_bright": "ଛବି ବହୁତ ଅଧିକ ଉଜ୍ଜ୍ୱଳ (ଉଜ୍ଜ୍ୱଳତା: {v})। ଚମକ କିମ୍ବା ସିଧା ଆଲୋକରୁ ଦୂରେଇ ପୁଣି ଉଠାନ୍ତୁ।",
        "dd_blur": "ଉନ୍ନତି ପରେ ମଧ୍ୟ ଛବି ଝାପସା (ସ୍ପଷ୍ଟତା ସ୍କୋର: {v})। ହାତ ସ୍ଥିର ରଖି ପୁଣି ଉଠାନ୍ତୁ।",
        "dd_analyzing": "ବିଶ୍ଳେଷଣ ହେଉଛି...",
        "dd_heatmap": "ଗ୍ରାଡ୍-କ୍ୟାମ୍ ହିଟ୍‌ମ୍ୟାପ୍",
        "dd_result": "ଫଳାଫଳ",
        "dd_pred": "ଚିହ୍ନଟ ରୋଗ: {d}",
        "dd_conf": "ବିଶ୍ୱସନୀୟତା: {c}%",
        "dd_possible": "ସମ୍ଭାବ୍ୟ ରୋଗ: {d} (ଅନିଶ୍ଚିତ)",
        "dd_conf_low": "ବିଶ୍ୱସନୀୟତା: {c}% — ଅଧିକ ନିର୍ଭରଯୋଗ୍ୟ ଫଳ ପାଇଁ ସ୍ପଷ୍ଟ ଫଟୋ ପୁଣି ଉଠାନ୍ତୁ।",
        "dd_unable": "ଏହି ପତ୍ର କିମ୍ବା ରୋଗକୁ ଭରସାର ସହ ଚିହ୍ନଟ କରିପାରିଲା ନାହିଁ। ଏହା ଚିହ୍ନିତ ପତ୍ର ପ୍ରକାର ନୁହେଁ ହୋଇପାରେ, କିମ୍ବା ଛବିର ଗୁଣବତ୍ତା ଫଳକୁ ପ୍ରଭାବିତ କରୁଛି। ଦୟାକରି ସ୍ପଷ୍ଟ, ଭଲ ଆଲୋକରେ, ଗୋଟିଏ ପତ୍ରର ଫଟୋ ପୁଣି ଉଠାନ୍ତୁ।",
        "dd_severity": "ଗମ୍ଭୀରତା",
        "dd_affected": "ପ୍ରଭାବିତ ପତ୍ର କ୍ଷେତ୍ର",
        "dd_sev_level": "ଗମ୍ଭୀରତା: {l}",
        "dd_lvl_mild": "ହାଲୁକା",
        "dd_lvl_mod": "ମଧ୍ୟମ",
        "dd_lvl_sev": "ଗମ୍ଭୀର",
        "dd_aff_img": "ପ୍ରଭାବିତ ଅଂଶ (ଲାଲ)",
        "dd_prog": "ବ୍ୟାପିବାର ଅନୁମାନ",
        "dd_all_aff": "ସମ୍ପୂର୍ଣ୍ଣ ପତ୍ର ଆଗରୁ ପ୍ରଭାବିତ ହୋଇସାରିଛି।",
        "dd_prog_msg": "🍂 ଏହି ପତ୍ରର ପ୍ରାୟ **{s}%** ଅଂଶ ଖରାପ ହୋଇସାରିଛି। ଉପଚାର ନକଲେ ବାକି **{r}%** ପ୍ରାୟ **{a}–{b} ଦିନ** ମଧ୍ୟରେ ପ୍ରଭାବିତ ହୋଇପାରେ।",
        "dd_prog_note": "ଏହା କେବଳ ଅନୁମାନ। ପ୍ରକୃତ ବ୍ୟାପିବା ପାଣିପାଗ, ଗଛର ପ୍ରକାର ଏବଂ ଉପଚାର ଉପରେ ନିର୍ଭର କରେ।",
    },
})

# ------------------------------------------------------------ model setup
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

# --- Fixed model path: works no matter where "streamlit run" is called from ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "..", "..", "crop_disease_model.pth")


@st.cache_resource
def load_model():
    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model = model.to(device)
    model.eval()
    return model


model = load_model()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

gradients = None
activations = None


def backward_hook(module, grad_input, grad_output):
    global gradients
    gradients = grad_output[0]


def forward_hook(module, input, output):
    global activations
    activations = output


target_layer = model.layer4[-1]
for layer in (model.layer3[-1], target_layer):
    layer._forward_hooks.clear()
    layer._backward_hooks.clear()
target_layer.register_forward_hook(forward_hook)
target_layer.register_full_backward_hook(backward_hook)


# ------------------------------------------------------------ image checks
def check_blur(image, threshold=100.0):
    img_gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
    blur_score = cv2.Laplacian(img_gray, cv2.CV_64F).var()
    return blur_score >= threshold, blur_score


def check_brightness(image, low=40, high=220):
    img_gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
    brightness = np.mean(img_gray)
    return low <= brightness <= high, brightness


def enhance_dark_image(image):
    img_array = np.array(image).astype(np.float32)
    gamma = 0.5
    corrected = 255.0 * (img_array / 255.0) ** gamma
    corrected = np.clip(corrected, 0, 255).astype(np.uint8)
    return Image.fromarray(corrected)


def sharpen_image(image):
    img_array = np.array(image)
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    sharpened = cv2.filter2D(img_array, -1, kernel)
    return Image.fromarray(sharpened)


@st.cache_resource
def load_clip():
    m = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").eval()
    p = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
    return m, p


LEAF_LABELS = [
    "a close-up photo of a plant leaf",
    "a close-up photo of a diseased plant leaf with spots",
]
OTHER_LABELS = [
    "a photo of a person",
    "a photo of a face",
    "a photo of a room or wall",
    "a photo of an animal",
    "a photo of an object",
    "a photo of food",
    "a photo of a building or landscape",
    "a photo of text or a screenshot",
]


def is_likely_leaf(image, threshold=0.5):
    m, p = load_clip()
    labels = LEAF_LABELS + OTHER_LABELS
    with torch.no_grad():
        inputs = p(text=labels, images=image, return_tensors="pt", padding=True)
        probs = m(**inputs).logits_per_image.softmax(dim=1)[0]
    leaf_prob = probs[:len(LEAF_LABELS)].sum().item()
    return leaf_prob >= threshold, leaf_prob


def predict_with_gradcam(image):
    input_tensor = transform(image).unsqueeze(0).to(device)
    input_tensor.requires_grad_()

    outputs = model(input_tensor)
    probabilities = torch.softmax(outputs, dim=1)
    confidence, predicted_idx = torch.max(probabilities, 1)
    predicted_class = class_names[predicted_idx.item()]
    confidence_score = confidence.item() * 100

    model.zero_grad()
    class_score = outputs[0, predicted_idx]
    class_score.backward()

    pooled_gradients = torch.mean(gradients, dim=[0, 2, 3])
    weighted_activations = activations[0].detach().clone()
    for i in range(weighted_activations.shape[0]):
        weighted_activations[i, :, :] *= pooled_gradients[i]

    heatmap = torch.mean(weighted_activations, dim=0).detach().cpu().numpy()
    heatmap = np.maximum(heatmap, 0)
    heatmap /= (np.max(heatmap) + 1e-8)

    orig_img = np.array(image.resize((224, 224)))
    heatmap_resized = cv2.resize(heatmap, (224, 224))
    heatmap_colored = cv2.applyColorMap(np.uint8(255 * heatmap_resized), cv2.COLORMAP_JET)
    heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)

    overlay = np.uint8(0.5 * orig_img + 0.5 * heatmap_colored)
    return predicted_class, confidence_score, overlay


def estimate_severity(image):
    img = np.array(image)
    scale = 512 / max(img.shape[:2])
    img = cv2.resize(img, None, fx=scale, fy=scale)
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)

    healthy_green = cv2.inRange(hsv, (35, 40, 40), (90, 255, 255))
    diseased_color = cv2.inRange(hsv, (8, 50, 40), (35, 255, 255))

    leaf_candidate = cv2.bitwise_or(healthy_green, diseased_color)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    leaf_candidate = cv2.morphologyEx(leaf_candidate, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(leaf_candidate, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    leaf_mask = np.zeros(leaf_candidate.shape, dtype=np.uint8)
    cv2.drawContours(leaf_mask, [largest], -1, 255, thickness=cv2.FILLED)

    dark_spots = cv2.inRange(hsv, (0, 0, 0), (180, 255, 70))
    diseased = cv2.bitwise_or(diseased_color, dark_spots)
    diseased = cv2.bitwise_and(diseased, leaf_mask)

    # Blade-only mask (no stalk), used just for the percentage
    stalk_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35))
    blade_mask = cv2.morphologyEx(leaf_mask, cv2.MORPH_OPEN, stalk_kernel)

    blade_area = cv2.countNonZero(blade_mask)
    if blade_area == 0:
        return None
    severity = cv2.countNonZero(cv2.bitwise_and(diseased, blade_mask)) / blade_area * 100

    if severity < 10:
        level = "Mild"
    elif severity < 30:
        level = "Moderate"
    else:
        level = "Severe"

    overlay = img.copy()
    overlay[diseased > 0] = (255, 0, 0)
    overlay = cv2.addWeighted(img, 0.5, overlay, 0.5, 0)
    return severity, level, overlay


LEVEL_KEY = {"Mild": "dd_lvl_mild", "Moderate": "dd_lvl_mod", "Severe": "dd_lvl_sev"}

SPREAD_RATES = [
    ("Late_blight", 15), ("Spider_mites", 8), ("Powdery_mildew", 6),
    ("Bacterial_spot", 6), ("Early_blight", 5), ("Septoria", 5),
    ("Target_Spot", 5), ("Leaf_Mold", 5), ("Black_rot", 5),
    ("Leaf_scorch", 5), ("Leaf_blight", 5), ("Cercospora", 5),
    ("Northern_Leaf_Blight", 5), ("rust", 3), ("scab", 3),
    ("Esca", 3), ("Haunglongbing", 2), ("Virus", 2), ("mosaic", 2),
]


def estimate_progression(disease, severity, weather_factor):
    rate = next((r for key, r in SPREAD_RATES if key.lower() in disease.lower()), 5)
    rate *= weather_factor
    remaining = max(100 - severity, 0)
    if remaining == 0:
        return 0, 0
    fastest = remaining / (rate * 1.4)
    slowest = remaining / (rate * 0.7)
    return max(1, round(fastest)), max(1, round(slowest))


def disease_name(label):
    """Disease shown in the chosen language (hand-written first, then automatic)."""
    lang = get_lang()
    if lang == "en":
        return label
    try:
        crop, cond = parse_label(label)
        c = CROPS.get(crop, {}).get(lang) or auto(crop)
        d = CONDS.get(cond, {}).get(lang) or auto(cond)
        return f"{c}: {d}"
    except Exception:
        return auto(label)


# ------------------------------------------------------------ weather + location helpers
@st.cache_data(ttl=600)
def get_live_weather(lat, lon):
    r = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,precipitation",
                "timezone": "auto"},
        timeout=10,
    ).json()
    c = r["current"]
    return c["temperature_2m"], c["relative_humidity_2m"], c["precipitation"]


@st.cache_data(ttl=3600)
def find_place(name):
    r = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": name, "count": 1},
        timeout=10,
    ).json()
    if r.get("results"):
        x = r["results"][0]
        return x["latitude"], x["longitude"], f'{x["name"]}, {x.get("admin1", "")}'
    return None


def auto_weather_factor(temp, humidity, rain):
    """Returns (factor, translation key)"""
    if rain > 0 or humidity >= 75 or (20 <= temp <= 30 and humidity >= 65):
        return 1.5, "dd_wf_high"
    if temp >= 32 and humidity < 50:
        return 0.6, "dd_wf_low"
    return 1.0, "dd_wf_norm"


@st.cache_data(ttl=3600)
def reverse_place(lat, lon):
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"lat": lat, "lon": lon, "format": "json", "zoom": 14, "addressdetails": 1},
            headers={"User-Agent": "AgriSense-student-project"},
            timeout=10,
        ).json()
        a = r.get("address", {})
        area = a.get("village") or a.get("suburb") or a.get("town") or a.get("hamlet") or ""
        city = a.get("city") or a.get("town") or a.get("county") or a.get("state_district") or ""
        parts = [p for p in [area, city, a.get("state", "")] if p]
        names = list(dict.fromkeys(parts))
        if names:
            return ", ".join(names)
    except Exception:
        pass
    try:
        r = requests.get(
            "https://api.bigdatacloud.net/data/reverse-geocode-client",
            params={"latitude": lat, "longitude": lon, "localityLanguage": "en"},
            timeout=10,
        ).json()
        parts = [r.get("locality"), r.get("city"), r.get("principalSubdivision")]
        names = list(dict.fromkeys([p for p in parts if p]))
        if names:
            return ", ".join(names)
    except Exception:
        pass
    return None

def log_scan(file, disease, severity):
    key = (st.session_state.get("user"), file.file_id)
    if st.session_state.get("logged_scan") != key:  # avoid saving the same photo on every rerun
        save_history("Disease scan", f"{disease}, damage {severity:.0f}%")
        st.session_state["logged_scan"] = key
# ------------------------------------------------------------ page
st.title("🌿 " + t("dd_title"))
st.write(t("dd_intro"))

input_method = st.radio(t("dd_input"), ["upload", "camera"],
                        format_func=lambda o: t("dd_opt_" + o), horizontal=True)

if input_method == "upload":
    uploaded_file = st.file_uploader(t("dd_upload"), type=["jpg", "jpeg", "png"])
else:
    uploaded_file = st.camera_input(t("dd_camera"))

st.subheader("📍 " + t("dd_loc_head"))
manual = st.checkbox(t("dd_manual"))

lat = lon = place_name = None
if manual:
    place = st.text_input(t("dd_place_in"))
    if place:
        found = find_place(place)
        if found:
            lat, lon, place_name = found
        else:
            st.warning(t("dd_not_found"))
else:
    loc = get_geolocation()
    if loc and "coords" in loc:
        lat, lon = loc["coords"]["latitude"], loc["coords"]["longitude"]
        place_name = reverse_place(round(lat, 4), round(lon, 4)) or t("dd_here", lat=f"{lat:.2f}", lon=f"{lon:.2f}")
    elif st.session_state.get("lat") is not None:
        # reuse the location Home / Weather Risk already found
        lat, lon = st.session_state["lat"], st.session_state["lon"]
        place_name = st.session_state.get("place") or t("dd_here", lat=f"{lat:.2f}", lon=f"{lon:.2f}")
    else:
        st.info(t("dd_allow"))

weather_factor = 1.0
if lat is not None:
    try:
        temp, humidity, rain = get_live_weather(lat, lon)
        weather_factor, weather_key = auto_weather_factor(temp, humidity, rain)
        st.session_state["weather"] = {"temp_c": temp, "humidity": humidity}
        st.success(f"📍 {auto(place_name)}")
        w1, w2, w3 = st.columns(3)
        w1.metric(t("dd_temp"), f"{temp} °C")
        w2.metric(t("humidity"), f"{humidity}%")
        w3.metric(t("dd_rain"), f"{rain} mm")
        st.caption(t("dd_cond", c=t(weather_key)))
    except Exception:
        st.warning(t("dd_wx_fail"))

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")

    is_leaf, leaf_prob = is_likely_leaf(image)
    if not is_leaf:
        st.image(image, caption=t("dd_uploaded"), width=300)
        st.error(t("dd_not_leaf", p=f"{leaf_prob*100:.0f}"))
        st.stop()

    col1, col2 = st.columns(2)
    with col1:
        st.image(image, caption=t("dd_uploaded"), use_container_width=True)

    is_bright_ok, brightness = check_brightness(image)
    is_sharp, blur_score = check_blur(image)

    corrected = False

    if not is_bright_ok and brightness < 40:
        image = enhance_dark_image(image)
        corrected = True
        is_bright_ok, brightness = check_brightness(image)

    if not is_sharp:
        image = sharpen_image(image)
        corrected = True
        is_sharp, blur_score = check_blur(image)

    if corrected:
        st.info(t("dd_enhanced"))

    if not is_bright_ok:
        if brightness < 40:
            st.error(t("dd_dark", v=f"{brightness:.1f}"))
        else:
            st.error(t("dd_bright", v=f"{brightness:.1f}"))
    elif not is_sharp:
        st.error(t("dd_blur", v=f"{blur_score:.1f}"))
    else:
        with st.spinner(t("dd_analyzing")):
            disease, confidence, overlay = predict_with_gradcam(image)

        if confidence >= 35:
            st.session_state["last_result"] = {"label": disease, "severity_pct": None, "image": image}
            st.session_state["last_label"] = disease   # Remedies page opens on this disease
        else:
            st.session_state.pop("last_result", None)

        with col2:
            st.image(overlay, caption=t("dd_heatmap"), use_container_width=True)

        st.subheader(t("dd_result"))
        shown = disease_name(disease)

        if confidence >= 60:
            st.success(t("dd_pred", d=shown))
            st.write(t("dd_conf", c=f"{confidence:.2f}"))
        elif confidence >= 35:
            st.warning(t("dd_possible", d=shown))
            st.write(t("dd_conf_low", c=f"{confidence:.2f}"))
        else:
            st.error(t("dd_unable"))

        if "healthy" not in disease.lower() and confidence >= 35:
            result = estimate_severity(image)
            if result is not None:
                severity, level, sev_overlay = result
                st.session_state["last_result"]["severity_pct"] = severity
                st.session_state["severity_pct"] = severity   # Salvage slider starts from this value
                save_scan(uploaded_file, disease, confidence, severity)
                log_scan(uploaded_file, disease, severity)
                st.subheader(t("dd_severity"))
                s1, s2 = st.columns(2)
                with s1:
                    st.metric(t("dd_affected"), f"{severity:.1f}%")
                    st.progress(min(int(severity), 100))
                    lvl = t(LEVEL_KEY[level])
                    if level == "Mild":
                        st.success(t("dd_sev_level", l=lvl))
                    elif level == "Moderate":
                        st.warning(t("dd_sev_level", l=lvl))
                    else:
                        st.error(t("dd_sev_level", l=lvl))
                with s2:
                    st.image(sev_overlay, caption=t("dd_aff_img"), use_container_width=True)

                st.subheader(t("dd_prog"))
                d_min, d_max = estimate_progression(disease, severity, weather_factor)
                if d_max == 0:
                    st.error(t("dd_all_aff"))
                else:
                    st.warning(t("dd_prog_msg", s=f"{severity:.0f}", r=f"{100 - severity:.0f}",
                                 a=d_min, b=d_max))
                st.caption(t("dd_prog_note"))

        if "healthy" in disease.lower():
            save_scan(uploaded_file, disease, confidence, 0)
            log_scan(uploaded_file, disease, 0)