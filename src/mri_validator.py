"""
MRI Image Validator
Rule-based validation to detect if an image is a valid MRI scan
"""

import numpy as np
import cv2


def validate_mri_image(image):
    """
    Validate if an image is a valid MRI scan using rule-based checks
    
    Args:
        image: Input image as numpy array (can be RGB or grayscale)
    
    Returns:
        dict: {
            'is_mri': bool,
            'confidence': float (0-1),
            'reason': str
        }
    """
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    else:
        gray = image.copy()
    
    score = 0
    reasons = []
    
    # Check 1: Grayscale-like (MRI scans are typically grayscale)
    if len(image.shape) == 2:
        score += 0.3
        reasons.append("Grayscale image")
    elif len(image.shape) == 3:
        # Check if RGB channels are similar (grayscale stored as RGB)
        r, g, b = image[:,:,0], image[:,:,1], image[:,:,2]
        channel_similarity = np.mean(np.abs(r.astype(float) - g.astype(float))) + \
                           np.mean(np.abs(g.astype(float) - b.astype(float))) + \
                           np.mean(np.abs(r.astype(float) - b.astype(float)))
        if channel_similarity < 30:  # Low channel difference
            score += 0.2
            reasons.append("Grayscale-like RGB")
    
    # Check 2: Intensity distribution (MRI has specific intensity range)
    mean_intensity = np.mean(gray)
    std_intensity = np.std(gray)
    
    # MRI typically has moderate contrast
    if 20 < mean_intensity < 200:
        score += 0.2
        reasons.append(f"Valid intensity range (mean={mean_intensity:.1f})")
    
    # Check 3: Texture characteristics (MRI has smooth gradients)
    # Calculate gradient magnitude
    grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
    mean_gradient = np.mean(gradient_magnitude)
    
    # MRI scans have moderate gradient (not too flat, not too sharp)
    if 5 < mean_gradient < 50:
        score += 0.2
        reasons.append(f"Valid texture (gradient={mean_gradient:.1f})")
    
    # Check 4: Aspect ratio (MRI slices are typically square or near-square)
    h, w = gray.shape
    aspect_ratio = min(h, w) / max(h, w)
    if aspect_ratio > 0.7:
        score += 0.1
        reasons.append(f"Valid aspect ratio ({aspect_ratio:.2f})")
    
    # Normalize score to 0-1
    confidence = min(score, 1.0)
    
    # Threshold for MRI detection
    is_mri = confidence >= 0.6
    
    return {
        'is_mri': is_mri,
        'confidence': confidence,
        'reason': '; '.join(reasons) if reasons else "No MRI characteristics detected"
    }


def is_mri_scan(image, threshold=0.6):
    """
    Quick check if image is an MRI scan
    
    Args:
        image: Input image as numpy array
        threshold: Confidence threshold (default 0.6)
    
    Returns:
        bool: True if MRI scan, False otherwise
    """
    result = validate_mri_image(image)
    return result['is_mri'] and result['confidence'] >= threshold
