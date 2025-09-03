"""
Entity matching system using sentence-transformers for CrokBot.
"""

import asyncio
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass
import structlog
from datetime import datetime
import json
import hashlib
from pathlib import Path

# ML imports
try:
    from sentence_transformers import SentenceTransformer, util
    import torch
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("Warning: sentence-transformers not available. Install with: pip install sentence-transformers")

logger = structlog.get_logger()


@dataclass
class EntityCandidate:
    """Represents a candidate entity for matching."""
    entity_id: str
    entity_type: str  # lead, company, contact, etc.
    text_fields: Dict[str, str]  # field_name -> text_value
    metadata: Dict[str, Any]  # additional entity data
    confidence: float = 0.0
    match_score: float = 0.0
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
    
    def get_text_representation(self) -> str:
        """Get a text representation for embedding."""
        text_parts = []
        for field, value in self.text_fields.items():
            if value and isinstance(value, str):
                text_parts.append(f"{field}: {value}")
        return " | ".join(text_parts)
    
    def get_hash(self) -> str:
        """Get a hash of the entity for deduplication."""
        text_repr = self.get_text_representation()
        return hashlib.md5(text_repr.encode()).hexdigest()


@dataclass
class EntityMatch:
    """Represents a match between entities."""
    source_entity: EntityCandidate
    target_entity: EntityCandidate
    similarity_score: float
    confidence_score: float
    match_type: str  # exact, fuzzy, partial
    matched_fields: List[str]
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()


class EntityMatcher:
    """Main entity matching class using sentence-transformers."""
    
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        similarity_threshold: float = 0.7,
        max_candidates: int = 100,
        batch_size: int = 32,
        device: Optional[str] = None
    ):
        self.model_name = model_name
        self.similarity_threshold = similarity_threshold
        self.max_candidates = max_candidates
        self.batch_size = batch_size
        
        # Set device
        if device is None:
            if torch.cuda.is_available():
                self.device = "cuda"
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                self.device = "mps"
            else:
                self.device = "cpu"
        else:
            self.device = device
        
        # Initialize model
        self.model = None
        self._initialize_model()
        
        # Entity storage
        self.entities: Dict[str, EntityCandidate] = {}
        self.entity_embeddings: Dict[str, np.ndarray] = {}
        self.entity_index: Dict[str, List[str]] = {}  # entity_type -> entity_ids
        
        # Statistics
        self.match_stats = {
            "total_matches": 0,
            "exact_matches": 0,
            "fuzzy_matches": 0,
            "partial_matches": 0
        }
    
    def _initialize_model(self):
        """Initialize the sentence transformer model."""
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            logger.warning("Sentence-transformers not available. Entity matching will be limited.")
            return
        
        try:
            logger.info(f"Loading sentence transformer model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name, device=self.device)
            logger.info(f"Model loaded successfully on device: {self.device}")
        except Exception as e:
            logger.error(f"Failed to load model {self.model_name}: {e}")
            raise
    
    def add_entity(self, entity: EntityCandidate) -> str:
        """Add an entity to the matcher."""
        entity_hash = entity.get_hash()
        
        if entity_hash in self.entities:
            logger.debug(f"Entity already exists: {entity_hash}")
            return entity_hash
        
        # Store entity
        self.entities[entity_hash] = entity
        
        # Add to type index
        if entity.entity_type not in self.entity_index:
            self.entity_index[entity.entity_type] = []
        self.entity_index[entity.entity_type].append(entity_hash)
        
        # Generate embedding
        try:
            embedding = self._generate_embedding(entity.get_text_representation())
            self.entity_embeddings[entity_hash] = embedding
        except Exception as e:
            logger.warning(f"Failed to generate embedding for entity {entity_hash}: {e}")
        
        logger.debug(f"Added entity: {entity_hash} ({entity.entity_type})")
        return entity_hash
    
    def _generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text."""
        if self.model is None:
            raise RuntimeError("Model not initialized")
        
        try:
            embedding = self.model.encode(text, convert_to_tensor=True, device=self.device)
            return embedding.cpu().numpy()
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            raise
    
    def _generate_embeddings_batch(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for multiple texts in batch."""
        if self.model is None:
            raise RuntimeError("Model not initialized")
        
        try:
            embeddings = self.model.encode(texts, convert_to_tensor=True, device=self.device)
            return embeddings.cpu().numpy()
        except Exception as e:
            logger.error(f"Failed to generate batch embeddings: {e}")
            raise
    
    def find_matches(
        self,
        query_entity: EntityCandidate,
        entity_types: Optional[List[str]] = None,
        min_similarity: Optional[float] = None
    ) -> List[EntityMatch]:
        """Find matches for a query entity."""
        if min_similarity is None:
            min_similarity = self.similarity_threshold
        
        try:
            # Generate query embedding
            query_embedding = self._generate_embedding(query_entity.get_text_representation())
            
            # Get candidate entities
            candidates = self._get_candidates(query_entity, entity_types)
            
            if not candidates:
                return []
            
            # Calculate similarities
            similarities = self._calculate_similarities(query_embedding, candidates)
            
            # Filter and rank matches
            matches = self._filter_and_rank_matches(
                query_entity, candidates, similarities, min_similarity
            )
            
            return matches
            
        except Exception as e:
            logger.error(f"Failed to find matches for entity {query_entity.entity_id}: {e}")
            return []
    
    def _get_candidates(
        self,
        query_entity: EntityCandidate,
        entity_types: Optional[List[str]] = None
    ) -> List[EntityCandidate]:
        """Get candidate entities for matching."""
        candidates = []
        
        # Determine entity types to search
        if entity_types is None:
            entity_types = list(self.entity_index.keys())
        
        # Collect candidates
        for entity_type in entity_types:
            if entity_type in self.entity_index:
                for entity_id in self.entity_index[entity_type]:
                    if entity_id in self.entities:
                        candidates.append(self.entities[entity_id])
        
        # Limit candidates
        if len(candidates) > self.max_candidates:
            candidates = candidates[:self.max_candidates]
        
        return candidates
    
    def _calculate_similarities(
        self,
        query_embedding: np.ndarray,
        candidates: List[EntityCandidate]
    ) -> List[float]:
        """Calculate similarity scores between query and candidates."""
        similarities = []
        
        for candidate in candidates:
            candidate_id = candidate.get_hash()
            if candidate_id in self.entity_embeddings:
                candidate_embedding = self.entity_embeddings[candidate_id]
                
                # Calculate cosine similarity
                similarity = self._cosine_similarity(query_embedding, candidate_embedding)
                similarities.append(similarity)
            else:
                similarities.append(0.0)
        
        return similarities
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        try:
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return dot_product / (norm1 * norm2)
        except Exception:
            return 0.0
    
    def _filter_and_rank_matches(
        self,
        query_entity: EntityCandidate,
        candidates: List[EntityCandidate],
        similarities: List[float],
        min_similarity: float
    ) -> List[EntityMatch]:
        """Filter and rank matches based on similarity scores."""
        matches = []
        
        for i, (candidate, similarity) in enumerate(zip(candidates, similarities)):
            if similarity >= min_similarity:
                # Determine match type
                match_type = self._determine_match_type(query_entity, candidate, similarity)
                
                # Calculate confidence score
                confidence = self._calculate_confidence_score(query_entity, candidate, similarity)
                
                # Determine matched fields
                matched_fields = self._identify_matched_fields(query_entity, candidate)
                
                # Create match
                match = EntityMatch(
                    source_entity=query_entity,
                    target_entity=candidate,
                    similarity_score=similarity,
                    confidence_score=confidence,
                    match_type=match_type,
                    matched_fields=matched_fields
                )
                
                matches.append(match)
        
        # Sort by similarity score (descending)
        matches.sort(key=lambda x: x.similarity_score, reverse=True)
        
        # Update statistics
        self._update_match_stats(matches)
        
        return matches
    
    def _determine_match_type(
        self,
        query_entity: EntityCandidate,
        candidate: EntityCandidate,
        similarity: float
    ) -> str:
        """Determine the type of match."""
        if similarity >= 0.95:
            return "exact"
        elif similarity >= 0.8:
            return "fuzzy"
        else:
            return "partial"
    
    def _calculate_confidence_score(
        self,
        query_entity: EntityCandidate,
        candidate: EntityCandidate,
        similarity: float
    ) -> float:
        """Calculate confidence score for a match."""
        # Base confidence from similarity
        confidence = similarity
        
        # Boost confidence for exact field matches
        field_matches = 0
        total_fields = 0
        
        for field in query_entity.text_fields:
            if field in candidate.text_fields:
                total_fields += 1
                if query_entity.text_fields[field] == candidate.text_fields[field]:
                    field_matches += 1
        
        if total_fields > 0:
            field_accuracy = field_matches / total_fields
            confidence = (confidence + field_accuracy) / 2
        
        # Penalize for missing fields
        missing_fields = len(query_entity.text_fields) - len(candidate.text_fields)
        if missing_fields > 0:
            confidence *= 0.9
        
        return min(1.0, max(0.0, confidence))
    
    def _identify_matched_fields(
        self,
        query_entity: EntityCandidate,
        candidate: EntityCandidate
    ) -> List[str]:
        """Identify which fields matched between entities."""
        matched_fields = []
        
        for field in query_entity.text_fields:
            if field in candidate.text_fields:
                query_value = query_entity.text_fields[field]
                candidate_value = candidate.text_fields[field]
                
                if query_value and candidate_value:
                    # Simple exact match for now
                    if query_value.lower() == candidate_value.lower():
                        matched_fields.append(field)
        
        return matched_fields
    
    def _update_match_stats(self, matches: List[EntityMatch]):
        """Update match statistics."""
        self.match_stats["total_matches"] += len(matches)
        
        for match in matches:
            if match.match_type == "exact":
                self.match_stats["exact_matches"] += 1
            elif match.match_type == "fuzzy":
                self.match_stats["fuzzy_matches"] += 1
            elif match.match_type == "partial":
                self.match_stats["partial_matches"] += 1
    
    def batch_find_matches(
        self,
        query_entities: List[EntityCandidate],
        entity_types: Optional[List[str]] = None,
        min_similarity: Optional[float] = None,
        max_concurrent: int = 10
    ) -> List[List[EntityMatch]]:
        """Find matches for multiple entities concurrently."""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def find_matches_with_semaphore(entity):
            async with semaphore:
                return self.find_matches(entity, entity_types, min_similarity)
        
        # Create tasks
        tasks = [find_matches_with_semaphore(entity) for entity in query_entities]
        
        # Run concurrently
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we're already in an async context, use asyncio.create_task
            async def run_batch():
                return await asyncio.gather(*tasks)
            return asyncio.run(run_batch())
        else:
            # Run the event loop
            return loop.run_until_complete(asyncio.gather(*tasks))
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get matching statistics."""
        return {
            "total_entities": len(self.entities),
            "entity_types": list(self.entity_index.keys()),
            "entities_per_type": {t: len(ids) for t, ids in self.entity_index.items()},
            "match_stats": self.match_stats.copy(),
            "model_info": {
                "model_name": self.model_name,
                "device": self.device,
                "available": SENTENCE_TRANSFORMERS_AVAILABLE
            }
        }
    
    def clear_entities(self):
        """Clear all entities and embeddings."""
        self.entities.clear()
        self.entity_embeddings.clear()
        self.entity_index.clear()
        self.match_stats = {
            "total_matches": 0,
            "exact_matches": 0,
            "fuzzy_matches": 0,
            "partial_matches": 0
        }
        logger.info("Cleared all entities and embeddings")
    
    def save_embeddings(self, file_path: str):
        """Save entity embeddings to file."""
        try:
            embeddings_data = {
                "model_name": self.model_name,
                "embeddings": {
                    entity_id: embedding.tolist()
                    for entity_id, embedding in self.entity_embeddings.items()
                }
            }
            
            with open(file_path, 'w') as f:
                json.dump(embeddings_data, f)
            
            logger.info(f"Saved embeddings to {file_path}")
        except Exception as e:
            logger.error(f"Failed to save embeddings: {e}")
    
    def load_embeddings(self, file_path: str):
        """Load entity embeddings from file."""
        try:
            with open(file_path, 'r') as f:
                embeddings_data = json.load(f)
            
            # Verify model compatibility
            if embeddings_data["model_name"] != self.model_name:
                logger.warning(f"Model mismatch: saved={embeddings_data['model_name']}, current={self.model_name}")
            
            # Load embeddings
            for entity_id, embedding_list in embeddings_data["embeddings"].items():
                self.entity_embeddings[entity_id] = np.array(embedding_list)
            
            logger.info(f"Loaded embeddings from {file_path}")
        except Exception as e:
            logger.error(f"Failed to load embeddings: {e}")


# Factory function for easy creation
async def create_entity_matcher(
    model_name: str = "all-MiniLM-L6-v2",
    similarity_threshold: float = 0.7,
    max_candidates: int = 100,
    batch_size: int = 32,
    device: Optional[str] = None
) -> EntityMatcher:
    """Create an entity matcher instance."""
    return EntityMatcher(
        model_name=model_name,
        similarity_threshold=similarity_threshold,
        max_candidates=max_candidates,
        batch_size=batch_size,
        device=device
    )
