"""
ML package for CrokBot.
"""

from .entity_matcher import (
    EntityMatcher,
    EntityCandidate,
    EntityMatch,
    create_entity_matcher
)

from .confidence_scorer import (
    ConfidenceScorer,
    ConfidenceScore,
    ScoringFeatures,
    FeatureExtractor,
    create_confidence_scorer
)

__all__ = [
    # Entity matching
    "EntityMatcher",
    "EntityCandidate",
    "EntityMatch",
    "create_entity_matcher",
    
    # Confidence scoring
    "ConfidenceScorer",
    "ConfidenceScore",
    "ScoringFeatures",
    "FeatureExtractor",
    "create_confidence_scorer"
]
