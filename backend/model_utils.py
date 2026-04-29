"""
U-Net Architecture for Brain Tumor Segmentation
Based on Chapter 3 documentation specifications
Enhanced with Dice loss, dropout, and L2 regularization
"""

import tensorflow as tf
from tensorflow.keras import layers, Model, regularizers
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

try:
    from losses import combined_dice_bce_loss, dice_coefficient
    from metrics import iou_coefficient, sensitivity, specificity, precision
    USE_CUSTOM_LOSS = True
except ImportError:
    USE_CUSTOM_LOSS = False


def conv_block(inputs, num_filters, l2_reg=1e-4):
    """Double convolution block with batch normalization and L2 regularization"""
    x = layers.Conv2D(num_filters, 3, padding="same",
                     kernel_regularizer=regularizers.l2(l2_reg))(inputs)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)

    x = layers.Conv2D(num_filters, 3, padding="same",
                     kernel_regularizer=regularizers.l2(l2_reg))(x)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)

    return x


def encoder_block(inputs, num_filters, l2_reg=1e-4):
    """Encoder block: conv_block followed by max pooling"""
    x = conv_block(inputs, num_filters, l2_reg)
    p = layers.MaxPooling2D((2, 2))(x)
    return x, p


def decoder_block(inputs, skip_features, num_filters, l2_reg=1e-4):
    """Decoder block: upsampling, concatenation with skip connection, conv_block"""
    x = layers.Conv2DTranspose(num_filters, (2, 2), strides=2, padding="same",
                              kernel_regularizer=regularizers.l2(l2_reg))(inputs)
    x = layers.Concatenate()([x, skip_features])
    x = conv_block(x, num_filters, l2_reg)
    return x


def build_unet(input_shape=(128, 128, 1), num_classes=1, dropout_rate=0.3, l2_reg=1e-4):
    """
    Build U-Net model for brain tumor segmentation
    
    Args:
        input_shape: Tuple of (height, width, channels)
        num_classes: Number of output classes (1 for binary segmentation)
        dropout_rate: Dropout rate in bottleneck
        l2_reg: L2 regularization factor
    
    Returns:
        Keras Model instance
    """
    inputs = layers.Input(input_shape)
    
    # Encoder path (contracting)
    s1, p1 = encoder_block(inputs, 64, l2_reg)
    s2, p2 = encoder_block(p1, 128, l2_reg)
    s3, p3 = encoder_block(p2, 256, l2_reg)
    s4, p4 = encoder_block(p3, 512, l2_reg)
    
    # Bridge (bottleneck) with dropout
    b1 = conv_block(p4, 1024, l2_reg)
    b1 = layers.Dropout(dropout_rate)(b1)
    
    # Decoder path (expanding)
    d1 = decoder_block(b1, s4, 512, l2_reg)
    d2 = decoder_block(d1, s3, 256, l2_reg)
    d3 = decoder_block(d2, s2, 128, l2_reg)
    d4 = decoder_block(d3, s1, 64, l2_reg)
    
    # Output layer
    if num_classes == 1:
        outputs = layers.Conv2D(1, 1, padding="same", activation="sigmoid")(d4)
    else:
        outputs = layers.Conv2D(num_classes, 1, padding="same", activation="softmax")(d4)
    
    model = Model(inputs, outputs, name="U-Net")
    return model


def get_model(weights_path=None, use_dice_loss=True, learning_rate=1e-4, dropout_rate=0.3, l2_reg=1e-4):
    """
    Get U-Net model with custom loss and metrics
    
    Args:
        weights_path: Path to .h5 weights file (optional)
        use_dice_loss: Whether to use combined Dice + BCE loss
        learning_rate: Learning rate for Adam optimizer
        dropout_rate: Dropout rate in bottleneck
        l2_reg: L2 regularization factor
    
    Returns:
        Compiled Keras Model
    """
    model = build_unet(input_shape=(128, 128, 1), num_classes=1,
                      dropout_rate=dropout_rate, l2_reg=l2_reg)
    
    # Select loss function
    if use_dice_loss and USE_CUSTOM_LOSS:
        loss_fn = combined_dice_bce_loss
    else:
        loss_fn = "binary_crossentropy"
    
    # Compile with metrics
    metrics_list = ["accuracy"]
    
    if USE_CUSTOM_LOSS:
        metrics_list.extend([
            dice_coefficient,
            iou_coefficient,
            sensitivity,
            specificity,
            precision
        ])
    else:
        metrics_list.append(tf.keras.metrics.IoU(num_classes=2, target_class_ids=[1]))
    
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss=loss_fn,
        metrics=metrics_list
    )
    
    if weights_path:
        model.load_weights(weights_path)
    
    return model


def dummy_segmentation(image_array):
    """
    Perform dummy segmentation for testing purposes.
    This will be replaced with actual model inference when weights are available.
    
    Args:
        image_array: Preprocessed image array of shape (128, 128, 1)
    
    Returns:
        Tuple of (segmentation_mask, confidence, tumor_area_percentage)
    """
    import numpy as np
    
    # Create a dummy circular mask to simulate tumor detection
    h, w = image_array.shape[:2]
    center_y, center_x = h // 2 + np.random.randint(-20, 20), w // 2 + np.random.randint(-20, 20)
    radius = np.random.randint(15, 35)
    
    y, x = np.ogrid[:h, :w]
    mask = ((x - center_x) ** 2 + (y - center_y) ** 2 <= radius ** 2).astype(np.float32)
    
    # Add some noise to make it more realistic
    noise = np.random.normal(0, 0.1, mask.shape)
    mask = np.clip(mask + noise * 0.3, 0, 1)
    
    # Calculate metrics
    tumor_area_percentage = (np.sum(mask > 0.5) / (h * w)) * 100
    confidence = np.random.uniform(0.75, 0.95)
    
    return mask, confidence, tumor_area_percentage
