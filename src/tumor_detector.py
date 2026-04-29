"""
Tumor Presence Detector
Uses the trained classifier to detect if a tumor is present
"""

import numpy as np
import cv2
import tensorflow as tf
from pathlib import Path


class TumorDetector:
    """
    Tumor presence detector using trained classifier
    """
    
    def __init__(self, model_path="data/weights/classifier.keras"):
        """
        Initialize tumor detector
        
        Args:
            model_path: Path to trained classifier model
        """
        self.model_path = Path(model_path)
        self.model = None
        self.class_names = ['glioma', 'meningioma', 'notumor', 'pituitary']
        self.img_size = 224
        
    def load_model(self):
        """Load the trained classifier model"""
        if self.model is None and self.model_path.exists():
            self.model = tf.keras.models.load_model(self.model_path)
            print(f"Loaded tumor detector from {self.model_path}")
        return self.model is not None
    
    def preprocess(self, image):
        """
        Preprocess image for classifier
        
        Args:
            image: Input image (grayscale or RGB)
        
        Returns:
            Preprocessed image (224x224x3)
        """
        # Convert to RGB if grayscale
        if len(image.shape) == 2:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        else:
            image_rgb = image.copy()
        
        # Resize to classifier input size
        resized = cv2.resize(image_rgb, (self.img_size, self.img_size))
        
        # Normalize to [0, 1]
        normalized = resized.astype(np.float32) / 255.0
        
        return normalized
    
    def detect(self, image):
        """
        Detect if tumor is present in the image
        
        Args:
            image: Input image as numpy array
        
        Returns:
            dict: {
                'has_tumor': bool,
                'confidence': float,
                'tumor_type': str or None,
                'class_probabilities': dict
            }
        """
        if not self.load_model():
            # If model not loaded, return default (assume tumor for segmentation)
            return {
                'has_tumor': True,
                'confidence': 0.0,
                'tumor_type': None,
                'class_probabilities': {},
                'model_loaded': False
            }
        
        # Preprocess
        processed = self.preprocess(image)
        
        # Add batch dimension
        input_batch = np.expand_dims(processed, axis=0)
        
        # Predict
        predictions = self.model.predict(input_batch, verbose=0)[0]
        
        # Get class with highest probability
        predicted_class_idx = np.argmax(predictions)
        predicted_class = self.class_names[predicted_class_idx]
        confidence = predictions[predicted_class_idx]
        
        # Check if tumor is present
        has_tumor = predicted_class != 'notumor'
        
        # Create probability dictionary
        class_probs = {
            self.class_names[i]: float(predictions[i]) 
            for i in range(len(self.class_names))
        }
        
        return {
            'has_tumor': has_tumor,
            'confidence': float(confidence),
            'tumor_type': predicted_class if has_tumor else None,
            'class_probabilities': class_probs,
            'model_loaded': True
        }
    
    def get_tumor_type(self, image):
        """
        Get tumor type if tumor is present
        
        Args:
            image: Input image
        
        Returns:
            str: Tumor type or 'notumor' or None
        """
        result = self.detect(image)
        return result['tumor_type'] if result['has_tumor'] else 'notumor'


# Global detector instance
_detector = None


def get_detector(model_path="data/weights/classifier.keras"):
    """
    Get or create global tumor detector instance
    
    Args:
        model_path: Path to classifier model
    
    Returns:
        TumorDetector instance
    """
    global _detector
    if _detector is None:
        _detector = TumorDetector(model_path)
    return _detector
