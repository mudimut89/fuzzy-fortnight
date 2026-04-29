"""
Outcome Prediction Module for Brain Tumor Prognosis
Predicts tumor severity based on extracted features
"""

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib
from pathlib import Path


class TumorSeverityPredictor:
    """
    Predict tumor severity (Low/Medium/High) from extracted features
    """
    
    def __init__(self, model_type='gradient_boosting'):
        """
        Initialize predictor
        
        Args:
            model_type: Type of classifier ('gradient_boosting', 'random_forest', 'logistic')
        """
        self.model_type = model_type
        self.scaler = StandardScaler()
        self.model = None
        self.feature_names = None
        
        # Initialize model
        if model_type == 'gradient_boosting':
            self.model = GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=3,
                random_state=42
            )
        elif model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
        elif model_type == 'logistic':
            self.model = LogisticRegression(
                max_iter=1000,
                random_state=42
            )
        else:
            raise ValueError(f"Unknown model type: {model_type}")
    
    def rule_based_prediction(self, features):
        """
        Rule-based severity prediction (heuristic)
        
        Rules:
        - Low: tumor_area < 5% AND circularity > 0.7
        - Medium: tumor_area 5-15% OR circularity 0.5-0.7
        - High: tumor_area > 15% OR circularity < 0.5
        
        Args:
            features: Dictionary of tumor features
        
        Returns:
            severity_label (str), confidence (float)
        """
        tumor_area_pct = features.get('tumor_area_px', 0) / (128 * 128) * 100
        circularity = features.get('circularity', 0.5)
        
        confidence = 0.8  # Default confidence
        
        if tumor_area_pct < 5 and circularity > 0.7:
            severity = "Low"
            confidence = 0.85
        elif tumor_area_pct < 15 and circularity > 0.5:
            severity = "Medium"
            confidence = 0.75
        else:
            severity = "High"
            confidence = 0.80
        
        return severity, confidence
    
    def prepare_features(self, features_dict):
        """
        Convert features dictionary to feature vector
        
        Args:
            features_dict: Dictionary of tumor features
        
        Returns:
            Feature vector (numpy array)
        """
        # Define feature order
        feature_list = [
            'tumor_area_px',
            'tumor_area_mm2',
            'tumor_perimeter_px',
            'tumor_perimeter_mm',
            'aspect_ratio',
            'circularity',
            'solidity',
            'eccentricity',
            'extent',
            'centroid_x_norm',
            'centroid_y_norm',
            'bbox_area',
            'bbox_width',
            'bbox_height',
            'mean_intensity',
            'std_intensity',
            'min_intensity',
            'max_intensity',
            'median_intensity'
        ]
        
        self.feature_names = feature_list
        
        # Extract features in order
        vector = []
        for feat in feature_list:
            value = features_dict.get(feat, 0.0)
            vector.append(float(value))
        
        return np.array(vector).reshape(1, -1)
    
    def train(self, X, y):
        """
        Train the classifier
        
        Args:
            X: Feature matrix (n_samples, n_features)
            y: Labels (n_samples,)
        """
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        
        print(f"Model trained successfully using {self.model_type}")
    
    def predict(self, features_dict):
        """
        Predict severity from features
        
        Args:
            features_dict: Dictionary of tumor features
        
        Returns:
            severity_label (str), confidence (float)
        """
        if self.model is None:
            # Fall back to rule-based
            return self.rule_based_prediction(features_dict)
        
        # Prepare features
        X = self.prepare_features(features_dict)
        
        # Scale
        X_scaled = self.scaler.transform(X)
        
        # Predict
        pred_label = self.model.predict(X_scaled)[0]
        pred_proba = self.model.predict_proba(X_scaled)[0]
        
        # Get confidence
        confidence = np.max(pred_proba)
        
        # Map label to string
        label_map = {0: "Low", 1: "Medium", 2: "High"}
        severity = label_map.get(pred_label, "Unknown")
        
        return severity, confidence
    
    def save(self, path):
        """
        Save model and scaler
        
        Args:
            path: Path to save directory
        """
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        
        joblib.dump(self.model, path / "severity_model.pkl")
        joblib.dump(self.scaler, path / "severity_scaler.pkl")
        joblib.dump(self.feature_names, path / "feature_names.pkl")
        
        print(f"Model saved to {path}")
    
    def load(self, path):
        """
        Load model and scaler
        
        Args:
            path: Path to load directory
        """
        path = Path(path)
        
        self.model = joblib.load(path / "severity_model.pkl")
        self.scaler = joblib.load(path / "severity_scaler.pkl")
        self.feature_names = joblib.load(path / "feature_names.pkl")
        
        print(f"Model loaded from {path}")


def create_mock_training_data(n_samples=1000):
    """
    Create mock training data for demonstration
    In production, this would come from actual BraTS survival data
    
    Args:
        n_samples: Number of samples to generate
    
    Returns:
        X, y (features and labels)
    """
    np.random.seed(42)
    
    # Generate random features
    X = np.random.randn(n_samples, 19)
    
    # Ensure positive values for area-related features
    X[:, 0] = np.abs(X[:, 0]) * 1000  # tumor_area_px
    X[:, 1] = X[:, 0] * 0.01  # tumor_area_mm2
    X[:, 2] = np.abs(X[:, 2]) * 200  # tumor_perimeter_px
    X[:, 3] = X[:, 2] * 0.01  # tumor_perimeter_mm
    X[:, 11] = X[:, 0] * 1.5  # bbox_area
    X[:, 12] = np.abs(X[:, 12]) * 50 + 20  # bbox_width
    X[:, 13] = np.abs(X[:, 13]) * 50 + 20  # bbox_height
    
    # Normalize shape features to [0, 1]
    X[:, 5] = np.clip(np.abs(X[:, 5]), 0, 1)  # circularity
    X[:, 6] = np.clip(np.abs(X[:, 6]), 0, 1)  # solidity
    X[:, 7] = np.clip(np.abs(X[:, 7]), 0, 1)  # eccentricity
    X[:, 8] = np.clip(np.abs(X[:, 8]), 0, 1)  # extent
    
    # Normalize centroids to [0, 1]
    X[:, 9] = np.clip(np.abs(X[:, 9]), 0, 1)  # centroid_x_norm
    X[:, 10] = np.clip(np.abs(X[:, 10]), 0, 1)  # centroid_y_norm
    
    # Intensity features
    X[:, 14] = np.abs(X[:, 14]) * 100 + 50  # mean_intensity
    X[:, 15] = np.abs(X[:, 15]) * 30 + 10  # std_intensity
    X[:, 16] = np.maximum(0, X[:, 14] - X[:, 15])  # min_intensity
    X[:, 17] = X[:, 14] + X[:, 15]  # max_intensity
    X[:, 18] = X[:, 14]  # median_intensity
    
    # Generate labels based on heuristic rules
    y = []
    for i in range(n_samples):
        tumor_area_pct = X[i, 0] / (128 * 128) * 100
        circularity = X[i, 5]
        
        if tumor_area_pct < 5 and circularity > 0.7:
            y.append(0)  # Low
        elif tumor_area_pct < 15 and circularity > 0.5:
            y.append(1)  # Medium
        else:
            y.append(2)  # High
    
    y = np.array(y)
    
    # Add some noise to labels
    noise_idx = np.random.choice(n_samples, size=int(n_samples * 0.1), replace=False)
    y[noise_idx] = np.random.randint(0, 3, size=len(noise_idx))
    
    return X, y


def train_severity_model(output_dir="models/checkpoints"):
    """
    Train and save severity prediction model
    
    Args:
        output_dir: Directory to save model
    """
    print("Creating mock training data...")
    X, y = create_mock_training_data(n_samples=1000)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train model
    print("Training severity predictor...")
    predictor = TumorSeverityPredictor(model_type='gradient_boosting')
    predictor.train(X_train, y_train)
    
    # Evaluate
    print("\nEvaluating model...")
    y_pred = predictor.model.predict(predictor.scaler.transform(X_test))
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Low', 'Medium', 'High']))
    
    # Save model
    predictor.save(output_dir)
    
    print("\nSeverity model training completed!")
    
    return predictor


if __name__ == "__main__":
    # Train and save model
    predictor = train_severity_model()
    
    # Test with sample features
    sample_features = {
        'tumor_area_px': 5000,
        'tumor_area_mm2': 50.0,
        'tumor_perimeter_px': 300,
        'tumor_perimeter_mm': 3.0,
        'aspect_ratio': 1.2,
        'circularity': 0.8,
        'solidity': 0.9,
        'eccentricity': 0.3,
        'extent': 0.7,
        'centroid_x_norm': 0.5,
        'centroid_y_norm': 0.5,
        'bbox_area': 6000,
        'bbox_width': 80,
        'bbox_height': 75,
        'mean_intensity': 100.0,
        'std_intensity': 20.0,
        'min_intensity': 60.0,
        'max_intensity': 140.0,
        'median_intensity': 100.0
    }
    
    severity, confidence = predictor.predict(sample_features)
    print(f"\nSample prediction: {severity} (confidence: {confidence:.2f})")
