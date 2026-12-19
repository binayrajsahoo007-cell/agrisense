import streamlit as st
from PIL import Image
# Import your predict function from inference.py
from inference import predict, class_names 

st.set_page_config(page_title="Agrisence AI - Disease Detection", page_icon="🍃", layout="centered")

st.title("🍃 Crop Disease Diagnostics & Explainability")
st.caption("Upload or capture a photo of an affected leaf to detect diseases and view AI heatmaps.")

# Input method choice
upload_option = st.radio("Choose input method:", ["Upload Image", "Use Camera"], horizontal=True)

image_file = None
if upload_option == "Upload Image":
    image_file = st.file_uploader("Choose a leaf image...", type=["jpg", "jpeg", "png"])
else:
    image_file = st.camera_input("Take a picture of the affected leaf")

if image_file is not None:
    # Display the uploaded image
    image = Image.open(image_file).convert("RGB")
    st.image(image, caption="Selected Leaf", use_container_width=True)

    if st.button("Run AI Diagnosis", type="primary", use_container_width=True):
        with st.spinner("Analyzing leaf patterns and generating Grad-CAM..."):
            # Save temporary file to pass to your predict function if needed, 
            # or pass the PIL image directly depending on how your inference function is set up.
            temp_path = "temp_leaf.jpg"
            image.save(temp_path)
            
            # Run prediction
            disease_name, confidence = predict(temp_path)

            # Display results cleanly
            st.success("Diagnosis Complete!")
            col1, col2 = st.columns(2)
            col1.metric("Predicted Condition", disease_name.replace("___", " - "))
            col2.metric("Confidence Score", f"{confidence:.2f}%")

            # Optional: Add your Grad-CAM visualization display here
            st.markdown("---")
            st.markdown("### 🔍 Grad-CAM Explainability Heatmap")
            st.info("The heatmap highlights the localized infection areas the AI used to determine this disease.")
            # st.image("gradcam_output.jpg", caption="Grad-CAM Activation Map")