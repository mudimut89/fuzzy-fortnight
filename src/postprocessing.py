"""
Post-processing for Segmentation Masks
Thresholding, noise removal, boundary enhancement, morphological operations
"""

import numpy as np
import cv2
from scipy import ndimage


def threshold_mask(mask, threshold=0.7):
    """
    Apply threshold to convert probability mask to binary mask
    
    Args:
        mask: Probability mask from model (0-1)
        threshold: Threshold value (default 0.7 for reducing false positives)
    
    Returns:
        Binary mask (0 or 1)
    """
    binary_mask = (mask > threshold).astype(np.uint8)
    return binary_mask


def remove_small_objects(mask, min_size=100):
    """
    Remove small connected components (noise)
    
    Args:
        mask: Binary mask
        min_size: Minimum size of objects to keep (in pixels)
    
    Returns:
        Cleaned binary mask
    """
    # Label connected components
    labeled, num_features = ndimage.label(mask)
    
    # Calculate sizes
    sizes = ndimage.sum(mask, labeled, range(num_features + 1))
    
    # Remove small objects
    mask_cleaned = np.zeros_like(mask)
    for i in range(1, num_features + 1):
        if sizes[i] >= min_size:
            mask_cleaned[labeled == i] = 1
    
    return mask_cleaned


def fill_holes(mask):
    """
    Fill holes inside the tumor region
    
    Args:
        mask: Binary mask
    
    Returns:
        Mask with holes filled
    """
    # Use flood fill from corners to identify background
    h, w = mask.shape[:2]
    mask_flood = mask.copy()
    
    # Create a mask for flood fill
    mask_uint8 = (mask * 255).astype(np.uint8)
    
    # Flood fill from corners
    cv2.floodFill(mask_uint8, None, (0, 0), 255)
    cv2.floodFill(mask_uint8, None, (w-1, 0), 255)
    cv2.floodFill(mask_uint8, None, (0, h-1), 255)
    cv2.floodFill(mask_uint8, None, (w-1, h-1), 255)
    
    # Invert and combine with original
    holes = cv2.bitwise_not(mask_uint8)
    mask_filled = cv2.bitwise_or(mask, holes)
    
    return mask_filled


def morphological_opening(mask, kernel_size=3):
    """
    Morphological opening (erosion followed by dilation)
    Removes small noise and separates connected objects
    
    Args:
        mask: Binary mask
        kernel_size: Size of structuring element
    
    Returns:
        Processed mask
    """
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    mask_opened = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    return mask_opened


def morphological_closing(mask, kernel_size=3):
    """
    Morphological closing (dilation followed by erosion)
    Fills small holes and connects nearby objects
    
    Args:
        mask: Binary mask
        kernel_size: Size of structuring element
    
    Returns:
        Processed mask
    """
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    mask_closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask_closed


def morphological_dilation(mask, kernel_size=3, iterations=1):
    """
    Morphological dilation
    Expands the tumor region
    
    Args:
        mask: Binary mask
        kernel_size: Size of structuring element
        iterations: Number of iterations
    
    Returns:
        Dilated mask
    """
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    mask_dilated = cv2.dilate(mask, kernel, iterations=iterations)
    return mask_dilated


def morphological_erosion(mask, kernel_size=3, iterations=1):
    """
    Morphological erosion
    Shrinks the tumor region
    
    Args:
        mask: Binary mask
        kernel_size: Size of structuring element
        iterations: Number of iterations
    
    Returns:
        Eroded mask
    """
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    mask_eroded = cv2.erode(mask, kernel, iterations=iterations)
    return mask_eroded


def gaussian_blur_mask(mask, sigma=1.0):
    """
    Apply Gaussian blur to mask for smoother boundaries
    
    Args:
        mask: Binary mask
        sigma: Standard deviation for Gaussian kernel
    
    Returns:
        Smoothed probability mask
    """
    mask_float = mask.astype(np.float32)
    mask_blurred = ndimage.gaussian_filter(mask_float, sigma=sigma)
    return mask_blurred


def edge_enhancement(mask):
    """
    Enhance edges of the tumor region
    
    Args:
        mask: Binary mask
    
    Returns:
        Edge-enhanced mask
    """
    # Detect edges using Canny
    mask_uint8 = (mask * 255).astype(np.uint8)
    edges = cv2.Canny(mask_uint8, 50, 150)
    
    # Dilate edges
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    edges_dilated = cv2.dilate(edges, kernel, iterations=1)
    
    # Combine with original mask
    mask_enhanced = cv2.bitwise_or(mask_uint8, edges_dilated)
    
    return mask_enhanced.astype(np.float32) / 255.0


def largest_connected_component(mask):
    """
    Keep only the largest connected component
    
    Args:
        mask: Binary mask
    
    Returns:
        Mask with only largest component
    """
    labeled, num_features = ndimage.label(mask)
    
    if num_features == 0:
        return mask
    
    # Find largest component
    sizes = ndimage.sum(mask, labeled, range(num_features + 1))
    largest_label = np.argmax(sizes[1:]) + 1  # Skip background (label 0)
    
    # Keep only largest
    mask_largest = (labeled == largest_label).astype(np.uint8)
    
    return mask_largest


def smooth_boundaries(mask, method='gaussian', **kwargs):
    """
    Smooth boundaries of the tumor region
    
    Args:
        mask: Binary mask
        method: Smoothing method ('gaussian', 'bilateral')
        **kwargs: Additional parameters for smoothing
    
    Returns:
        Smoothed mask
    """
    mask_uint8 = (mask * 255).astype(np.uint8)
    
    if method == 'gaussian':
        sigma = kwargs.get('sigma', 2.0)
        mask_smooth = cv2.GaussianBlur(mask_uint8, (0, 0), sigmaX=sigma, sigmaY=sigma)
    elif method == 'bilateral':
        d = kwargs.get('d', 9)
        sigma_color = kwargs.get('sigma_color', 75)
        sigma_space = kwargs.get('sigma_space', 75)
        mask_smooth = cv2.bilateralFilter(mask_uint8, d, sigma_color, sigma_space)
    else:
        mask_smooth = mask_uint8
    
    # Normalize back to 0-1
    mask_smooth = mask_smooth.astype(np.float32) / 255.0
    
    return mask_smooth


def apply_crf_refinement(image, mask, iterations=5):
    """
    Refine segmentation using Conditional Random Field (CRF)
    This requires the pydensecrf library, falls back to simple smoothing if not available
    
    Args:
        image: Original image
        mask: Initial segmentation mask
        iterations: Number of CRF iterations
    
    Returns:
        Refined mask
    """
    try:
        import pydensecrf.densecrf as dcrf
        from pydensecrf.utils import unary_from_softmax
        
        # Prepare image
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        h, w = image.shape[:2]
        
        # Create CRF model
        d = dcrf.DenseCRF2D(w, h, 2)
        
        # Set unary potentials
        mask_expanded = np.stack([1 - mask, mask], axis=0)
        U = unary_from_softmax(mask_expanded)
        d.setUnaryEnergy(U)
        
        # Add pairwise potentials
        d.addPairwiseGaussian(sxy=(3, 3), compat=3)
        d.addPairwiseBilateral(sxy=(80, 80), srgb=(13, 13, 13), rgbim=image, compat=10)
        
        # Inference
        Q = d.inference(iterations)
        
        # Get result
        refined = np.array(Q).reshape((2, h, w)).transpose(1, 2, 0)
        refined_mask = refined[:, :, 1]
        
        return refined_mask
        
    except ImportError:
        # Fall back to bilateral filtering
        mask_uint8 = (mask * 255).astype(np.uint8)
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        refined = cv2.bilateralFilter(mask_uint8, 9, 75, 75)
        return refined.astype(np.float32) / 255.0


def full_postprocessing_pipeline(mask, original_image=None, config=None):
    """
    Apply full post-processing pipeline
    
    Args:
        mask: Probability mask from model
        original_image: Original image (optional, for CRF)
        config: Configuration dictionary with parameters
    
    Returns:
        Post-processed binary mask
    """
    if config is None:
        config = {
            'threshold': 0.7,  # Higher threshold to reduce false positives
            'min_size': 50,    # Minimum tumor size in pixels (filter small noise)
            'fill_holes': True,
            'morph_open': True,
            'morph_close': True,
            'largest_component': True,
            'smooth_boundaries': True,
            'use_crf': False
        }
    
    # Threshold
    mask = threshold_mask(mask, config['threshold'])
    
    # Remove small objects
    mask = remove_small_objects(mask, config['min_size'])
    
    # Fill holes
    if config['fill_holes']:
        mask = fill_holes(mask)
    
    # Morphological operations
    if config['morph_open']:
        mask = morphological_opening(mask, kernel_size=3)
    
    if config['morph_close']:
        mask = morphological_closing(mask, kernel_size=3)
    
    # Keep largest component
    if config['largest_component']:
        mask = largest_connected_component(mask)
    
    # Smooth boundaries
    if config['smooth_boundaries']:
        mask = smooth_boundaries(mask, method='gaussian', sigma=1.0)
    
    # CRF refinement (if available and requested)
    if config['use_crf'] and original_image is not None:
        mask = apply_crf_refinement(original_image, mask)
    
    # Final threshold to ensure binary
    mask = threshold_mask(mask, 0.5)
    
    return mask
