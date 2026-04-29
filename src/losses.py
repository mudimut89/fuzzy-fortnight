"""
Loss Functions for Brain Tumor Segmentation
Combined Dice Loss + Binary Cross-Entropy for better convergence
"""

import tensorflow as tf
from tensorflow.keras import backend as K


def dice_coefficient(y_true, y_pred, smooth=1e-8):
    """
    Calculate Dice coefficient
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        smooth: Smoothing factor to avoid division by zero
    
    Returns:
        Dice coefficient value
    """
    y_true_f = K.flatten(y_true)
    y_pred_f = K.flatten(y_pred)
    
    intersection = K.sum(y_true_f * y_pred_f)
    dice = (2. * intersection + smooth) / (K.sum(y_true_f) + K.sum(y_pred_f) + smooth)
    
    return dice


def dice_loss(y_true, y_pred, smooth=1e-8):
    """
    Dice loss (1 - Dice coefficient)
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        smooth: Smoothing factor to avoid division by zero
    
    Returns:
        Dice loss value
    """
    return 1 - dice_coefficient(y_true, y_pred, smooth)


def bce_loss(y_true, y_pred):
    """
    Binary Cross-Entropy loss
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
    
    Returns:
        BCE loss value
    """
    return tf.keras.losses.binary_crossentropy(y_true, y_pred)


def combined_dice_bce_loss(y_true, y_pred, dice_weight=0.5, bce_weight=0.5, smooth=1e-8):
    """
    Combined Dice Loss + Binary Cross-Entropy
    This combination helps with class imbalance and provides stable gradients
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        dice_weight: Weight for dice loss component
        bce_weight: Weight for BCE loss component
        smooth: Smoothing factor for dice calculation
    
    Returns:
        Combined loss value
    """
    dice = dice_loss(y_true, y_pred, smooth)
    bce = bce_loss(y_true, y_pred)
    
    return dice_weight * dice + bce_weight * bce


def focal_loss(y_true, y_pred, gamma=2.0, alpha=0.25):
    """
    Focal loss for handling class imbalance
    Focuses on hard-to-classify examples
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        gamma: Focusing parameter (higher = more focus on hard examples)
        alpha: Weighting factor for positive class
    
    Returns:
        Focal loss value
    """
    y_true = tf.cast(y_true, tf.float32)
    y_pred = tf.clip_by_value(y_pred, K.epsilon(), 1 - K.epsilon())
    
    bce = tf.keras.losses.binary_crossentropy(y_true, y_pred)
    p_t = y_true * y_pred + (1 - y_true) * (1 - y_pred)
    
    focal = tf.pow(1 - p_t, gamma)
    focal_loss = alpha * focal * bce
    
    return tf.reduce_mean(focal_loss)


def tversky_loss(y_true, y_pred, alpha=0.3, beta=0.7, smooth=1e-8):
    """
    Tversky loss - generalization of Dice loss
    Useful when you need to balance false positives and false negatives
    
    Args:
        y_true: Ground truth mask
        y_pred: Predicted mask
        alpha: Weight for false positives
        beta: Weight for false negatives
        smooth: Smoothing factor
    
    Returns:
        Tversky loss value
    """
    y_true_f = K.flatten(y_true)
    y_pred_f = K.flatten(y_pred)
    
    true_positives = K.sum(y_true_f * y_pred_f)
    false_positives = K.sum((1 - y_true_f) * y_pred_f)
    false_negatives = K.sum(y_true_f * (1 - y_pred_f))
    
    tversky = (true_positives + smooth) / (true_positives + alpha * false_positives + beta * false_negatives + smooth)
    
    return 1 - tversky
