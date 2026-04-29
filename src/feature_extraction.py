"""
Feature Extraction from Tumor Segmentation Masks
Extracts tumor size, shape, location, and intensity statistics
"""

import numpy as np
import cv2
from scipy import ndimage
from skimage import measure
from skimage.feature import graycomatrix, graycoprops


def extract_tumor_features(mask, original_image=None, voxel_spacing=(1.0, 1.0)):
    """
    Extract comprehensive tumor features from segmentation mask
    
    Args:
        mask: Binary segmentation mask (0 = background, 1 = tumor)
        original_image: Original MRI image for intensity statistics (optional)
        voxel_spacing: Tuple of (pixel_spacing_x, pixel_spacing_y) in mm
    
    Returns:
        Dictionary of extracted features
    """
    features = {}
    
    # Ensure binary mask
    mask_binary = (mask > 0.5).astype(np.uint8)
    
    # Check if tumor is present
    if np.sum(mask_binary) == 0:
        return {
            'tumor_area_px': 0,
            'tumor_area_mm2': 0,
            'tumor_perimeter_px': 0,
            'tumor_perimeter_mm': 0,
            'aspect_ratio': 0,
            'circularity': 0,
            'solidity': 0,
            'eccentricity': 0,
            'extent': 0,
            'centroid_x_norm': 0,
            'centroid_y_norm': 0,
            'location': 'No tumor detected',
            'bbox_area': 0,
            'bbox_width': 0,
            'bbox_height': 0,
            'mean_intensity': 0,
            'std_intensity': 0,
            'min_intensity': 0,
            'max_intensity': 0,
            'median_intensity': 0
        }
    
    # Basic size metrics
    tumor_pixels = np.sum(mask_binary)
    features['tumor_area_px'] = int(tumor_pixels)
    features['tumor_area_mm2'] = float(tumor_pixels * voxel_spacing[0] * voxel_spacing[1])
    
    # Perimeter
    contours, _ = cv2.findContours(mask_binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        perimeter = cv2.arcLength(contours[0], True)
        features['tumor_perimeter_px'] = float(perimeter)
        features['tumor_perimeter_mm'] = float(perimeter * np.mean(voxel_spacing))
    else:
        features['tumor_perimeter_px'] = 0.0
        features['tumor_perimeter_mm'] = 0.0
    
    # Bounding box
    x, y, w, h = cv2.boundingRect(mask_binary)
    features['bbox_area'] = int(w * h)
    features['bbox_width'] = int(w)
    features['bbox_height'] = int(h)
    features['aspect_ratio'] = float(max(w, h) / (min(w, h) + 1e-8))
    
    # Centroid (normalized to image dimensions)
    h_img, w_img = mask.shape[:2]
    M = cv2.moments(mask_binary)
    if M['m00'] != 0:
        cx = M['m10'] / M['m00']
        cy = M['m01'] / M['m00']
        features['centroid_x_norm'] = float(cx / w_img)
        features['centroid_y_norm'] = float(cy / h_img)
    else:
        features['centroid_x_norm'] = 0.5
        features['centroid_y_norm'] = 0.5
    
    # Shape descriptors
    features['circularity'] = calculate_circularity(mask_binary)
    features['solidity'] = calculate_solidity(mask_binary)
    features['eccentricity'] = calculate_eccentricity(mask_binary)
    features['extent'] = calculate_extent(mask_binary)
    
    # Location description
    features['location'] = get_tumor_location_description(mask_binary)
    
    # Intensity statistics (if original image provided)
    if original_image is not None:
        intensity_features = extract_intensity_statistics(original_image, mask_binary)
        features.update(intensity_features)
    else:
        features['mean_intensity'] = 0.0
        features['std_intensity'] = 0.0
        features['min_intensity'] = 0.0
        features['max_intensity'] = 0.0
        features['median_intensity'] = 0.0
    
    return features


def calculate_circularity(mask):
    """
    Calculate circularity (4*pi*area / perimeter^2)
    Perfect circle = 1.0
    """
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    
    area = cv2.contourArea(contours[0])
    perimeter = cv2.arcLength(contours[0], True)
    
    if perimeter == 0:
        return 0.0
    
    circularity = 4 * np.pi * area / (perimeter ** 2)
    return float(circularity)


def calculate_solidity(mask):
    """
    Calculate solidity (area / convex hull area)
    Convex shape = 1.0
    """
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    
    area = cv2.contourArea(contours[0])
    hull = cv2.convexHull(contours[0])
    hull_area = cv2.contourArea(hull)
    
    if hull_area == 0:
        return 0.0
    
    solidity = area / hull_area
    return float(solidity)


def calculate_eccentricity(mask):
    """
    Calculate eccentricity using image moments
    Circle = 0.0, line segment = 1.0
    """
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    
    if len(contours[0]) < 5:
        return 0.0
    
    ellipse = cv2.fitEllipse(contours[0])
    (center, axes, angle) = ellipse
    major_axis = max(axes)
    minor_axis = min(axes)
    
    if major_axis == 0:
        return 0.0
    
    eccentricity = np.sqrt(1 - (minor_axis / major_axis) ** 2)
    return float(eccentricity)


def calculate_extent(mask):
    """
    Calculate extent (area / bounding box area)
    """
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    
    area = cv2.contourArea(contours[0])
    x, y, w, h = cv2.boundingRect(contours[0])
    bbox_area = w * h
    
    if bbox_area == 0:
        return 0.0
    
    extent = area / bbox_area
    return float(extent)


def get_tumor_location_description(mask):
    """
    Generate human-readable tumor location description
    """
    if np.sum(mask) == 0:
        return "No tumor detected"
    
    h, w = mask.shape[:2]
    
    # Get centroid
    M = cv2.moments(mask)
    if M['m00'] != 0:
        cx = int(M['m10'] / M['m00'])
        cy = int(M['m01'] / M['m00'])
    else:
        cx, cy = w // 2, h // 2
    
    # Determine hemisphere
    hemisphere = "left" if cx < w / 2 else "right"
    
    # Determine vertical region
    if cy < h / 3:
        vertical = "superior"
        region = "frontal"
    elif cy > 2 * h / 3:
        vertical = "inferior"
        region = "occipital"
    else:
        vertical = "central"
        # Determine horizontal region
        if w / 3 < cx < 2 * w / 3:
            region = "central"
        else:
            region = "temporal"
    
    return f"{vertical.capitalize()} {hemisphere} {region} region"


def extract_intensity_statistics(image, mask):
    """
    Extract intensity statistics from original image within tumor region
    """
    # Ensure image is grayscale
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    
    # Get pixel values within tumor region
    tumor_pixels = image[mask > 0]
    
    if len(tumor_pixels) == 0:
        return {
            'mean_intensity': 0.0,
            'std_intensity': 0.0,
            'min_intensity': 0.0,
            'max_intensity': 0.0,
            'median_intensity': 0.0
        }
    
    return {
        'mean_intensity': float(np.mean(tumor_pixels)),
        'std_intensity': float(np.std(tumor_pixels)),
        'min_intensity': float(np.min(tumor_pixels)),
        'max_intensity': float(np.max(tumor_pixels)),
        'median_intensity': float(np.median(tumor_pixels))
    }


def extract_texture_features(image, mask, distances=[1], angles=[0]):
    """
    Extract texture features using Gray Level Co-occurrence Matrix (GLCM)
    """
    # Ensure grayscale
    if len(image.shape) == 3:
        image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    
    # Normalize to 0-255
    image_norm = ((image - image.min()) / (image.max() - image.min() + 1e-8) * 255).astype(np.uint8)
    
    # Get tumor region
    tumor_region = image_norm * mask
    
    # Crop to bounding box of tumor
    x, y, w, h = cv2.boundingRect(mask.astype(np.uint8))
    if w == 0 or h == 0:
        return {}
    
    tumor_crop = tumor_region[y:y+h, x:x+w]
    
    if tumor_crop.size == 0:
        return {}
    
    # Compute GLCM
    try:
        glcm = graycomatrix(tumor_crop, distances=distances, angles=angles, 
                           levels=256, symmetric=True, normed=True)
        
        # Extract properties
        contrast = graycoprops(glcm, 'contrast')[0, 0]
        dissimilarity = graycoprops(glcm, 'dissimilarity')[0, 0]
        homogeneity = graycoprops(glcm, 'homogeneity')[0, 0]
        energy = graycoprops(glcm, 'energy')[0, 0]
        correlation = graycoprops(glcm, 'correlation')[0, 0]
        
        return {
            'texture_contrast': float(contrast),
            'texture_dissimilarity': float(dissimilarity),
            'texture_homogeneity': float(homogeneity),
            'texture_energy': float(energy),
            'texture_correlation': float(correlation)
        }
    except:
        return {}
