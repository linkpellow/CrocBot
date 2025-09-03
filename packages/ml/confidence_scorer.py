"""
Confidence scoring system using LightGBM with calibration for CrokBot.
"""

import asyncio
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass
import structlog
from datetime import datetime
import json
import pickle
from pathlib import Path

# ML imports
try:
    import lightgbm as lgb
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import classification_report, roc_auc_score, brier_score_loss
    from sklearn.preprocessing import StandardScaler, LabelEncoder
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    print("Warning: LightGBM not available. Install with: pip install lightgbm scikit-learn")

logger = structlog.get_logger()


@dataclass
class ConfidenceScore:
    """Represents a confidence score for a field or entity."""
    field_name: str
    raw_score: float
    calibrated_score: float
    confidence_level: str  # low, medium, high, very_high
    features_used: List[str]
    model_version: str
    scored_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.scored_at is None:
            self.scored_at = datetime.utcnow()
    
    def is_high_confidence(self) -> bool:
        """Check if the confidence is high enough for production use."""
        return self.calibrated_score >= 0.7


@dataclass
class ScoringFeatures:
    """Represents features used for confidence scoring."""
    # Basic features
    text_length: float
    field_completeness: float
    format_validity: float
    
    # Validation features
    mx_valid: float
    smtp_valid: float
    phone_valid: float
    dnc_clean: float
    
    # Entity matching features
    similarity_score: float
    match_confidence: float
    matched_fields_count: float
    
    # Source quality features
    source_reliability: float
    freshness_score: float
    consistency_score: float
    
    # Derived features
    overall_quality: float
    risk_score: float
    
    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary for ML model input."""
        return {
            'text_length': self.text_length,
            'field_completeness': self.field_completeness,
            'format_validity': self.format_validity,
            'mx_valid': self.mx_valid,
            'smtp_valid': self.smtp_valid,
            'phone_valid': self.phone_valid,
            'dnc_clean': self.dnc_clean,
            'similarity_score': self.similarity_score,
            'match_confidence': self.match_confidence,
            'matched_fields_count': self.matched_fields_count,
            'source_reliability': self.source_reliability,
            'freshness_score': self.freshness_score,
            'consistency_score': self.consistency_score,
            'overall_quality': self.overall_quality,
            'risk_score': self.risk_score
        }
    
    def to_array(self) -> np.ndarray:
        """Convert to numpy array for ML model input."""
        return np.array(list(self.to_dict().values()))


class FeatureExtractor:
    """Extracts features for confidence scoring."""
    
    def __init__(self):
        self.feature_names = [
            'text_length', 'field_completeness', 'format_validity',
            'mx_valid', 'smtp_valid', 'phone_valid', 'dnc_clean',
            'similarity_score', 'match_confidence', 'matched_fields_count',
            'source_reliability', 'freshness_score', 'consistency_score',
            'overall_quality', 'risk_score'
        ]
    
    def extract_features(
        self,
        validation_result: Any,
        entity_match: Optional[Any] = None,
        source_metadata: Optional[Dict[str, Any]] = None
    ) -> ScoringFeatures:
        """Extract features from validation results and entity matches."""
        # Initialize with defaults
        features = ScoringFeatures(
            text_length=0.0,
            field_completeness=0.0,
            format_validity=0.0,
            mx_valid=0.0,
            smtp_valid=0.0,
            phone_valid=0.0,
            dnc_clean=0.0,
            similarity_score=0.0,
            match_confidence=0.0,
            matched_fields_count=0.0,
            source_reliability=0.0,
            freshness_score=0.0,
            consistency_score=0.0,
            overall_quality=0.0,
            risk_score=0.0
        )
        
        # Extract validation features
        if hasattr(validation_result, 'confidence_score'):
            features.format_validity = validation_result.confidence_score
        
        if hasattr(validation_result, 'mx_status'):
            features.mx_valid = 1.0 if validation_result.mx_status == "valid" else 0.0
        
        if hasattr(validation_result, 'smtp_status'):
            features.smtp_valid = 1.0 if validation_result.smtp_status == "safe" else 0.0
        
        if hasattr(validation_result, 'is_valid'):
            features.phone_valid = 1.0 if validation_result.is_valid else 0.0
        
        if hasattr(validation_result, 'dnc_flag'):
            features.dnc_clean = 0.0 if validation_result.dnc_flag else 1.0
        
        # Extract entity matching features
        if entity_match:
            features.similarity_score = getattr(entity_match, 'similarity_score', 0.0)
            features.match_confidence = getattr(entity_match, 'confidence_score', 0.0)
            features.matched_fields_count = len(getattr(entity_match, 'matched_fields', []))
        
        # Extract source quality features
        if source_metadata:
            features.source_reliability = source_metadata.get('reliability', 0.5)
            features.freshness_score = source_metadata.get('freshness', 0.5)
            features.consistency_score = source_metadata.get('consistency', 0.5)
        
        # Calculate derived features
        features.overall_quality = self._calculate_overall_quality(features)
        features.risk_score = self._calculate_risk_score(features)
        
        return features
    
    def _calculate_overall_quality(self, features: ScoringFeatures) -> float:
        """Calculate overall quality score."""
        quality_factors = [
            features.format_validity,
            features.mx_valid,
            features.smtp_valid,
            features.phone_valid,
            features.dnc_clean,
            features.similarity_score,
            features.source_reliability
        ]
        
        return np.mean([f for f in quality_factors if f > 0])
    
    def _calculate_risk_score(self, features: ScoringFeatures) -> float:
        """Calculate risk score (lower is better)."""
        risk_factors = [
            1.0 - features.format_validity,
            1.0 - features.mx_valid,
            1.0 - features.smtp_valid,
            1.0 - features.phone_valid,
            features.dnc_clean,  # DNC flag is a risk factor
            1.0 - features.similarity_score,
            1.0 - features.source_reliability
        ]
        
        return np.mean([f for f in risk_factors if f > 0])


class ConfidenceScorer:
    """Main confidence scoring class using LightGBM with calibration."""
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        calibration_method: str = "isotonic",
        confidence_thresholds: Optional[Dict[str, float]] = None
    ):
        self.model_path = model_path
        self.calibration_method = calibration_method
        
        # Default confidence thresholds
        self.confidence_thresholds = confidence_thresholds or {
            "low": 0.3,
            "medium": 0.5,
            "high": 0.7,
            "very_high": 0.9
        }
        
        # Initialize components
        self.feature_extractor = FeatureExtractor()
        self.model = None
        self.calibrator = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        
        # Model metadata
        self.model_metadata = {
            "version": "1.0.0",
            "created_at": datetime.utcnow().isoformat(),
            "features": self.feature_extractor.feature_names,
            "calibration_method": calibration_method
        }
        
        # Load model if path provided
        if model_path and Path(model_path).exists():
            self.load_model(model_path)
    
    def train_model(
        self,
        training_data: List[Tuple[ScoringFeatures, float]],
        validation_split: float = 0.2,
        random_state: int = 42
    ) -> Dict[str, Any]:
        """Train the confidence scoring model."""
        if not LIGHTGBM_AVAILABLE:
            raise RuntimeError("LightGBM not available. Install with: pip install lightgbm scikit-learn")
        
        try:
            # Prepare data
            X = np.array([features.to_array() for features, _ in training_data])
            y = np.array([label for _, label in training_data])
            
            # Split data
            X_train, X_val, y_train, y_val = train_test_split(
                X, y, test_size=validation_split, random_state=random_state, stratify=y
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_val_scaled = self.scaler.transform(X_val)
            
            # Encode labels
            y_train_encoded = self.label_encoder.fit_transform(y_train)
            y_val_encoded = self.label_encoder.transform(y_val)
            
            # Train LightGBM model
            self.model = self._train_lightgbm(X_train_scaled, y_train_encoded, X_val_scaled, y_val_encoded)
            
            # Calibrate model
            self.calibrator = self._calibrate_model(X_val_scaled, y_val_encoded)
            
            # Evaluate model
            evaluation_results = self._evaluate_model(X_val_scaled, y_val_encoded)
            
            # Update metadata
            self.model_metadata.update({
                "trained_at": datetime.utcnow().isoformat(),
                "training_samples": len(X_train),
                "validation_samples": len(X_val),
                "evaluation_results": evaluation_results
            })
            
            logger.info("Confidence scoring model trained successfully")
            return evaluation_results
            
        except Exception as e:
            logger.error(f"Failed to train model: {e}")
            raise
    
    def _train_lightgbm(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray
    ) -> lgb.LGBMClassifier:
        """Train LightGBM classifier."""
        # LightGBM parameters
        params = {
            'objective': 'binary',
            'metric': 'auc',
            'boosting_type': 'gbdt',
            'num_leaves': 31,
            'learning_rate': 0.05,
            'feature_fraction': 0.9,
            'bagging_fraction': 0.8,
            'bagging_freq': 5,
            'verbose': -1,
            'random_state': 42
        }
        
        # Create dataset
        train_data = lgb.Dataset(X_train, label=y_train)
        val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)
        
        # Train model
        model = lgb.train(
            params,
            train_data,
            valid_sets=[val_data],
            num_boost_round=1000,
            early_stopping_rounds=50,
            verbose_eval=False
        )
        
        return model
    
    def _calibrate_model(self, X_val: np.ndarray, y_val: np.ndarray) -> CalibratedClassifierCV:
        """Calibrate the model for better probability estimates."""
        # Create base classifier from LightGBM model
        base_classifier = lgb.LGBMClassifier()
        base_classifier._Booster = self.model
        
        # Calibrate
        calibrator = CalibratedClassifierCV(
            base_classifier,
            cv="prefit",
            method=self.calibration_method
        )
        
        # Fit calibrator on validation data
        calibrator.fit(X_val, y_val)
        
        return calibrator
    
    def _evaluate_model(self, X_val: np.ndarray, y_val: np.ndarray) -> Dict[str, Any]:
        """Evaluate the trained model."""
        # Get predictions
        y_pred_proba = self.calibrator.predict_proba(X_val)[:, 1]
        y_pred = (y_pred_proba > 0.5).astype(int)
        
        # Calculate metrics
        auc_score = roc_auc_score(y_val, y_pred_proba)
        brier_score = brier_score_loss(y_val, y_pred_proba)
        
        # Classification report
        report = classification_report(y_val, y_pred, output_dict=True)
        
        return {
            "auc_score": auc_score,
            "brier_score": brier_score,
            "classification_report": report
        }
    
    def score_confidence(
        self,
        features: ScoringFeatures,
        field_name: str = "unknown"
    ) -> ConfidenceScore:
        """Score confidence for given features."""
        if self.model is None or self.calibrator is None:
            # Return default score if model not trained
            return ConfidenceScore(
                field_name=field_name,
                raw_score=0.5,
                calibrated_score=0.5,
                confidence_level="medium",
                features_used=features.to_dict().keys(),
                model_version=self.model_metadata.get("version", "untrained")
            )
        
        try:
            # Prepare features
            X = features.to_array().reshape(1, -1)
            X_scaled = self.scaler.transform(X)
            
            # Get raw predictions
            raw_score = self.model.predict(X_scaled, num_iteration=self.model.best_iteration)[0]
            
            # Get calibrated probabilities
            calibrated_proba = self.calibrator.predict_proba(X_scaled)[0, 1]
            
            # Determine confidence level
            confidence_level = self._get_confidence_level(calibrated_proba)
            
            return ConfidenceScore(
                field_name=field_name,
                raw_score=float(raw_score),
                calibrated_score=float(calibrated_proba),
                confidence_level=confidence_level,
                features_used=list(features.to_dict().keys()),
                model_version=self.model_metadata.get("version", "untrained")
            )
            
        except Exception as e:
            logger.error(f"Failed to score confidence: {e}")
            # Return default score on error
            return ConfidenceScore(
                field_name=field_name,
                raw_score=0.5,
                calibrated_score=0.5,
                confidence_level="medium",
                features_used=features.to_dict().keys(),
                model_version=self.model_metadata.get("version", "error")
            )
    
    def _get_confidence_level(self, score: float) -> str:
        """Get confidence level based on score."""
        if score >= self.confidence_thresholds["very_high"]:
            return "very_high"
        elif score >= self.confidence_thresholds["high"]:
            return "high"
        elif score >= self.confidence_thresholds["medium"]:
            return "medium"
        else:
            return "low"
    
    def batch_score_confidence(
        self,
        features_list: List[Tuple[ScoringFeatures, str]]
    ) -> List[ConfidenceScore]:
        """Score confidence for multiple feature sets."""
        scores = []
        
        for features, field_name in features_list:
            score = self.score_confidence(features, field_name)
            scores.append(score)
        
        return scores
    
    def save_model(self, model_path: str):
        """Save the trained model and components."""
        try:
            model_data = {
                "model": self.model,
                "calibrator": self.calibrator,
                "scaler": self.scaler,
                "label_encoder": self.label_encoder,
                "metadata": self.model_metadata,
                "confidence_thresholds": self.confidence_thresholds
            }
            
            with open(model_path, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"Model saved to {model_path}")
            
        except Exception as e:
            logger.error(f"Failed to save model: {e}")
            raise
    
    def load_model(self, model_path: str):
        """Load a trained model and components."""
        try:
            with open(model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data["model"]
            self.calibrator = model_data["calibrator"]
            self.scaler = model_data["scaler"]
            self.label_encoder = model_data["label_encoder"]
            self.model_metadata = model_data["metadata"]
            self.confidence_thresholds = model_data["confidence_thresholds"]
            
            logger.info(f"Model loaded from {model_path}")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model."""
        return {
            "is_trained": self.model is not None and self.calibrator is not None,
            "metadata": self.model_metadata.copy(),
            "confidence_thresholds": self.confidence_thresholds.copy(),
            "feature_names": self.feature_extractor.feature_names
        }
    
    def update_confidence_thresholds(self, new_thresholds: Dict[str, float]):
        """Update confidence thresholds."""
        self.confidence_thresholds.update(new_thresholds)
        logger.info(f"Updated confidence thresholds: {new_thresholds}")


# Factory function for easy creation
async def create_confidence_scorer(
    model_path: Optional[str] = None,
    calibration_method: str = "isotonic",
    confidence_thresholds: Optional[Dict[str, float]] = None
) -> ConfidenceScorer:
    """Create a confidence scorer instance."""
    return ConfidenceScorer(
        model_path=model_path,
        calibration_method=calibration_method,
        confidence_thresholds=confidence_thresholds
    )
