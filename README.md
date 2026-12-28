# AgriSense

A Streamlit app that helps farmers detect leaf diseases and act on them.

## Features

- Leaf disease detection (ResNet18) with Grad-CAM and severity estimate
- CLIP check that rejects non-leaf photos
- Weather-based disease risk
- Remedies, nearby shops, crop prices and salvage ideas
- Multi Language features  (translation in progress)

## Tech Stack

Python, PyTorch, Streamlit, OpenCV, Transformers (CLIP)

## Run locally

    pip install -r requirements.txt
    streamlit run src/Home.p