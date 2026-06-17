# The 3 Key Visual Features to Extract

# Instead of just looking at raw pixels, you will want to use OpenCV to extract three specific pieces of information to feed into your Scikit-Learn model:
# 1. Color Distribution (HSV Space)

# Minerals like Amethyst (purple), Malachite (striped green), or Sulfur (yellow) rely heavily on color.

#     The Trick: Don't use standard RGB. Convert your images to HSV (Hue, Saturation, Value) using cv2.cvtColor(img, cv2.COLOR_BGR2HSV).

#     Why: The "Hue" channel captures the pure color regardless of whether the stone is in a shadow or under a bright light. The "Saturation" channel will help separate vibrant crystals from dull, gray rocks.

# 2. "Shininess" and Highlights (Value Channel)

# Tumbled stones and crystalline facets reflect light sharply, creating bright white spots (specular highlights).

#     The Trick: Look at the Value (brightness) channel in HSV. You can threshold the image to find pixels close to 255 (pure white) to calculate what percentage of the stone is reflecting direct light. Tumbled stones and glassy crystals will have high reflectivity, while matte minerals like turquoise or jasper will not.

# 3. Surface Texture and Facets (Haralick Textures or LBP)

# A raw quartz point has sharp, straight edges, while a tumbled amethyst is perfectly round and smooth.

#     The Trick: Use Local Binary Patterns (LBP) or Gray-Level Co-occurrence Matrices (GLCM) via the skimage.feature library (which plays perfectly with Scikit-Learn).

#     Why: These algorithms look at pixel neighborhoods to determine if a surface is completely uniform and smooth (tumbled) or highly textured and grainy (raw mineral matrix).

import os
import cv2
import numpy as np

from skimage.feature import local_binary_pattern
# from sklearn.ensemble import RandomForestClassifier
# from sklearn.svm import SVC
# from sklearn.pipeline import make_pipeline
# from sklearn.preprocessing import StandardScaler

#returning 1d numpy vector
def extract_crystal_features(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None
    
    # Resize to a standard size
    img = cv2.resize(img, (200, 200))
    
    # 1. COLOR FEATURES (Using HSV)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # Calculate histogram for Hue and Saturation
    hist = cv2.calcHist([hsv], [0, 1], None, [12, 8], [0, 180, 0, 256])
    color_feat = cv2.normalize(hist, hist).flatten()
    
    # 2. SHININESS FEATURE (Specular highlights)
    v_channel = hsv[:, :, 2]
    # Count how many pixels are extremely bright (reflecting light)
    shiny_pixels = np.sum(v_channel > 240) / v_channel.size
    shiny_feat = np.array([shiny_pixels])
    
    # 3. TEXTURE FEATURE (Local Binary Patterns for roughness/smoothness)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # LBP parameters: radius=3, points=24
    lbp = local_binary_pattern(gray, 24, 3, method="uniform")
    (lbp_hist, _) = np.histogram(lbp.ravel(), bins=np.arange(0, 26), range=(0, 25))
    lbp_feat = lbp_hist.astype("float")
    lbp_feat /= (lbp_feat.sum() + 1e-6) # Normalize
    
    # Combine all features into one long vector for Scikit-Learn
    final_features = np.hstack([color_feat, shiny_feat, lbp_feat])
    return final_features