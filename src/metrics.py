"""
Evaluation Metrics for Brain Tumor Segmentation
Includes Dice, IoU, Sensitivity, Specificity, Precision, Recall
"""

import tensorflow as tf
from tensorflow.keras import backend as K
import numpy as np


def iou_coefficient(y_true, y_pred, smooth=1e-8):
    """
    Intersection over Union (IoU) / Jaccard Index
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        smooth: Smoothing factor to avoid division by zero
    
    Returns:
        IoU value
    """
    y_true_f = K.flatten(y_true)
    y_pred_f = K.flatten(y_pred)
    
    intersection = K.sum(y_true_f * y_pred_f)
    union = K.sum(y_true_f) + K.sum(y_pred_f) - intersection
    
    iou = (intersection + smooth) / (union + smooth)
    
    return iou


def sensitivity(y_true, y_pred, smooth=1e-8):
    """
    Sensitivity / Recall / True Positive Rate
    Measures how well the model detects actual tumors
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        smooth: Smoothing factor to avoid division by zero
    
    Returns:
        Sensitivity value
    """
    y_true_f = K.flatten(y_true)
    y_pred_f = K.flatten(y_pred)
    
    true_positives = K.sum(y_true_f * y_pred_f)
    false_negatives = K.sum(y_true_f * (1 - y_pred_f))
    
    sensitivity = (true_positives + smooth) / (true_positives + false_negatives + smooth)
    
    return sensitivity


def specificity(y_true, y_pred, smooth=1e-8):
    """
    Specificity / True Negative Rate
    Measures how well the model identifies non-tumor regions
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        smooth: Smoothing factor to avoid division by zero
    
    Returns:
        Specificity value
    """
    y_true_f = K.flatten(y_true)
    y_pred_f = K.flatten(y_pred)
    
    true_negatives = K.sum((1 - y_true_f) * (1 - y_pred_f))
    false_positives = K.sum((1 - y_true_f) * y_pred_f)
    
    specificity = (true_negatives + smooth) / (true_negatives + false_positives + smooth)
    
    return specificity


def precision(y_true, y_pred, smooth=1e-8):
    """
    Precision / Positive Predictive Value
    Measures how many predicted tumor pixels are actually tumor
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        smooth: Smoothing factor to avoid division by zero
    
    Returns:
        Precision value
    """
    y_true_f = K.flatten(y_true)
    y_pred_f = K.flatten(y_pred)
    
    true_positives = K.sum(y_true_f * y_pred_f)
    false_positives = K.sum((1 - y_true_f) * y_pred_f)
    
    precision = (true_positives + smooth) / (true_positives + false_positives + smooth)
    
    return precision


def hausdorff_distance_95(y_true, y_pred):
    """
    95th percentile Hausdorff Distance
    Measures the maximum distance between boundaries (robust to outliers)
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
    
    Returns:
        95th percentile Hausdorff distance
    """
    # Convert to binary
    y_true_bin = (y_true > 0.5).astype(np.uint8)
    y_pred_bin = (y_pred > 0.5).astype(np.uint8)
    
    # Get contours
    from scipy.ndimage import distance_transform_edt
    
    # Distance from true to pred
    dist_true_to_pred = distance_transform_edt(1 - y_pred_bin)
    dist_pred_to_true = distance_transform_edt(1 - y_true_bin)
    
    # Get distances at boundary points
    true_boundary_dist = dist_true_to_pred[y_true_bin > 0]
    pred_boundary_dist = dist_pred_to_true[y_pred_bin > 0]
    
    if len(true_boundary_dist) == 0 or len(pred_boundary_dist) == 0:
        return 0.0
    
    # 95th percentile
    hd95 = max(
        np.percentile(true_boundary_dist, 95),
        np.percentile(pred_boundary_dist, 95)
    )
    
    return hd95


def surface_dice(y_true, y_pred, tolerance=1.0):
    """
    Surface Dice coefficient
    Similar to Hausdorff but averages over surface distances
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        tolerance: Distance tolerance in pixels
    
    Returns:
        Surface Dice value
    """
    from scipy.ndimage import distance_transform_edt
    
    y_true_bin = (y_true > 0.5).astype(np.uint8)
    y_pred_bin = (y_pred > 0.5).astype(np.uint8)
    
    # Distance maps
    dist_true_to_pred = distance_transform_edt(1 - y_pred_bin)
    dist_pred_to_true = distance_transform_edt(1 - y_true_bin)
    
    # Surface points
    true_surface = y_true_bin > 0
    pred_surface = y_pred_bin > 0
    
    if np.sum(true_surface) == 0 or np.sum(pred_surface) == 0:
        return 0.0
    
    # Count points within tolerance
    true_within = np.sum(dist_true_to_pred[true_surface] <= tolerance)
    pred_within = np.sum(dist_pred_to_true[pred_surface] <= tolerance)
    
    total_surface = np.sum(true_surface) + np.sum(pred_surface)
    
    surface_dice = (true_within + pred_within) / (total_surface + 1e-8)
    
    return surface_dice


def pixel_accuracy(y_true, y_pred):
    """
    Overall pixel accuracy
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
    
    Returns:
        Pixel accuracy value
    """
    y_true_f = K.flatten(y_true)
    y_pred_f = K.flatten(y_pred)
    
    correct = K.sum(K.cast(K.equal(y_true_f, K.round(y_pred_f)), tf.float32))
    total = K.prod(K.cast(K.shape(y_true_f), tf.float32))
    
    accuracy = correct / total
    
    return accuracy
