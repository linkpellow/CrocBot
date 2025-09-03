#!/usr/bin/env python3
"""
Demo script for Phase 6 - Entity Resolution & Confidence.
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from packages.ml import create_entity_matcher, create_confidence_scorer
from packages.ml import EntityCandidate, ScoringFeatures
from packages.validation import create_email_validator, create_phone_validator


async def demo_entity_matching():
    """Demo the entity matching system."""
    print("🔍 Entity Matching Demo")
    print("=" * 40)
    
    try:
        # Create entity matcher
        print("🔧 Creating entity matcher...")
        entity_matcher = await create_entity_matcher(
            model_name="all-MiniLM-L6-v2",
            similarity_threshold=0.6,
            max_candidates=50
        )
        
        print("✅ Entity matcher created successfully")
        print(f"📊 Model info: {entity_matcher.get_statistics()}")
        print()
        
        # Create sample entities
        print("📝 Creating sample entities...")
        sample_entities = [
            EntityCandidate(
                entity_id="lead_001",
                entity_type="lead",
                text_fields={
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john.doe@gmail.com",
                    "company": "TechCorp Inc",
                    "title": "Software Engineer"
                },
                metadata={"source": "linkedin", "confidence": 0.8}
            ),
            EntityCandidate(
                entity_id="lead_002",
                entity_type="lead",
                text_fields={
                    "first_name": "Jane",
                    "last_name": "Smith",
                    "email": "jane.smith@yahoo.com",
                    "company": "Innovation Labs",
                    "title": "Product Manager"
                },
                metadata={"source": "website", "confidence": 0.9}
            ),
            EntityCandidate(
                entity_id="lead_003",
                entity_type="lead",
                text_fields={
                    "first_name": "Bob",
                    "last_name": "Johnson",
                    "email": "bob.johnson@techcorp.com",
                    "company": "TechCorp Inc",
                    "title": "Senior Developer"
                },
                metadata={"source": "email", "confidence": 0.7}
            ),
            EntityCandidate(
                entity_id="lead_004",
                entity_type="lead",
                text_fields={
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john.doe@techcorp.com",
                    "company": "TechCorp Inc",
                    "title": "Software Engineer"
                },
                metadata={"source": "crm", "confidence": 0.95}
            )
        ]
        
        # Add entities to matcher
        for entity in sample_entities:
            entity_hash = entity_matcher.add_entity(entity)
            print(f"  ✅ Added entity: {entity.entity_id} -> {entity_hash}")
        
        print(f"📊 Total entities: {len(entity_matcher.entities)}")
        print()
        
        # Test entity matching
        print("🔍 Testing entity matching...")
        print("-" * 30)
        
        query_entity = EntityCandidate(
            entity_id="query_001",
            entity_type="lead",
            text_fields={
                "first_name": "John",
                "last_name": "Doe",
                "email": "john.doe@techcorp.com",
                "company": "TechCorp Inc",
                "title": "Software Engineer"
            },
            metadata={"source": "manual_entry"}
        )
        
        print(f"Query entity: {query_entity.get_text_representation()}")
        print()
        
        # Find matches
        matches = entity_matcher.find_matches(query_entity, min_similarity=0.5)
        
        print(f"Found {len(matches)} matches:")
        for i, match in enumerate(matches, 1):
            print(f"  {i}. Match Type: {match.match_type}")
            print(f"     Similarity: {match.similarity_score:.3f}")
            print(f"     Confidence: {match.confidence_score:.3f}")
            print(f"     Target: {match.target_entity.entity_id}")
            print(f"     Matched Fields: {', '.join(match.matched_fields)}")
            print()
        
        # Test batch matching
        print("📦 Batch Matching Demo")
        print("-" * 20)
        
        query_entities = [
            EntityCandidate(
                entity_id="batch_001",
                entity_type="lead",
                text_fields={
                    "first_name": "Alice",
                    "last_name": "Brown",
                    "email": "alice.brown@example.com",
                    "company": "StartupXYZ"
                },
                metadata={"source": "batch_upload"}
            ),
            EntityCandidate(
                entity_id="batch_002",
                entity_type="lead",
                text_fields={
                    "first_name": "Charlie",
                    "last_name": "Wilson",
                    "email": "charlie.wilson@techcorp.com",
                    "company": "TechCorp Inc"
                },
                metadata={"source": "batch_upload"}
            )
        ]
        
        batch_matches = entity_matcher.batch_find_matches(query_entities)
        
        for i, (query, matches_list) in enumerate(zip(query_entities, batch_matches)):
            print(f"Batch query {i+1}: {query.entity_id}")
            print(f"  Found {len(matches_list)} matches")
            if matches_list:
                best_match = matches_list[0]
                print(f"  Best match: {best_match.target_entity.entity_id} (score: {best_match.similarity_score:.3f})")
            print()
        
        # Get final statistics
        final_stats = entity_matcher.get_statistics()
        print("📊 Final Entity Matching Statistics:")
        print(f"  Total entities: {final_stats['total_entities']}")
        print(f"  Entity types: {', '.join(final_stats['entity_types'])}")
        print(f"  Match stats: {final_stats['match_stats']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Entity matching demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_confidence_scoring():
    """Demo the confidence scoring system."""
    print("🎯 Confidence Scoring Demo")
    print("=" * 40)
    
    try:
        # Create confidence scorer
        print("🔧 Creating confidence scorer...")
        confidence_scorer = await create_confidence_scorer(
            calibration_method="isotonic",
            confidence_thresholds={
                "low": 0.3,
                "medium": 0.5,
                "high": 0.7,
                "very_high": 0.9
            }
        )
        
        print("✅ Confidence scorer created successfully")
        print(f"📊 Model info: {confidence_scorer.get_model_info()}")
        print()
        
        # Create sample scoring features
        print("📝 Creating sample scoring features...")
        sample_features = [
            ScoringFeatures(
                text_length=0.8,
                field_completeness=0.9,
                format_validity=0.95,
                mx_valid=1.0,
                smtp_valid=1.0,
                phone_valid=0.0,  # No phone
                dnc_clean=1.0,
                similarity_score=0.85,
                match_confidence=0.9,
                matched_fields_count=3.0,
                source_reliability=0.9,
                freshness_score=0.8,
                consistency_score=0.85,
                overall_quality=0.0,  # Will be calculated
                risk_score=0.0  # Will be calculated
            ),
            ScoringFeatures(
                text_length=0.6,
                field_completeness=0.7,
                format_validity=0.8,
                mx_valid=0.0,
                smtp_valid=0.0,
                phone_valid=0.9,
                dnc_clean=0.0,  # DNC flagged
                similarity_score=0.6,
                match_confidence=0.7,
                matched_fields_count=2.0,
                source_reliability=0.6,
                freshness_score=0.5,
                consistency_score=0.6,
                overall_quality=0.0,
                risk_score=0.0
            ),
            ScoringFeatures(
                text_length=0.9,
                field_completeness=1.0,
                format_validity=0.98,
                mx_valid=1.0,
                smtp_valid=1.0,
                phone_valid=0.95,
                dnc_clean=1.0,
                similarity_score=0.95,
                match_confidence=0.98,
                matched_fields_count=4.0,
                source_reliability=0.95,
                freshness_score=0.9,
                consistency_score=0.95,
                overall_quality=0.0,
                risk_score=0.0
            )
        ]
        
        # Score confidence for each feature set
        print("🎯 Scoring confidence...")
        print("-" * 25)
        
        field_names = ["email_validation", "phone_validation", "high_quality_lead"]
        
        for i, (features, field_name) in enumerate(zip(sample_features, field_names)):
            print(f"Scoring {field_name}:")
            
            # Calculate derived features
            features.overall_quality = features._calculate_overall_quality(features)
            features.risk_score = features._calculate_risk_score(features)
            
            print(f"  Overall quality: {features.overall_quality:.3f}")
            print(f"  Risk score: {features.risk_score:.3f}")
            
            # Score confidence
            confidence_score = confidence_scorer.score_confidence(features, field_name)
            
            print(f"  Raw score: {confidence_score.raw_score:.3f}")
            print(f"  Calibrated score: {confidence_score.calibrated_score:.3f}")
            print(f"  Confidence level: {confidence_score.confidence_level}")
            print(f"  High confidence: {'✅ Yes' if confidence_score.is_high_confidence() else '❌ No'}")
            print()
        
        # Test batch scoring
        print("📦 Batch Confidence Scoring Demo")
        print("-" * 35)
        
        features_list = [(features, field_name) for features, field_name in zip(sample_features, field_names)]
        batch_scores = confidence_scorer.batch_score_confidence(features_list)
        
        print(f"Batch processed {len(batch_scores)} feature sets:")
        for score in batch_scores:
            print(f"  {score.field_name}: {score.confidence_level} ({score.calibrated_score:.3f})")
        
        print()
        
        # Test confidence thresholds
        print("🎚️ Confidence Thresholds Demo")
        print("-" * 30)
        
        test_scores = [0.2, 0.4, 0.6, 0.8, 0.95]
        for score in test_scores:
            level = confidence_scorer._get_confidence_level(score)
            print(f"  Score {score:.2f} -> {level}")
        
        return True
        
    except Exception as e:
        print(f"❌ Confidence scoring demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def demo_integration():
    """Demo integration between validation, entity matching, and confidence scoring."""
    print("🔗 Integration Demo")
    print("=" * 40)
    
    try:
        # Create all components
        print("🔧 Creating integrated components...")
        
        email_validator = await create_email_validator()
        phone_validator = await create_phone_validator()
        entity_matcher = await create_entity_matcher()
        confidence_scorer = await create_confidence_scorer()
        
        print("✅ All components created successfully")
        print()
        
        # Sample lead data
        print("📋 Processing sample lead...")
        sample_lead = {
            "first_name": "Sarah",
            "last_name": "Chen",
            "email": "sarah.chen@microsoft.com",
            "phone": "+1-555-123-4567",
            "company": "Microsoft Corporation",
            "title": "Senior Product Manager"
        }
        
        print(f"Lead: {sample_lead['first_name']} {sample_lead['last_name']} at {sample_lead['company']}")
        print()
        
        # Step 1: Validate contact information
        print("🔍 Step 1: Contact Validation")
        print("-" * 30)
        
        email_result = await email_validator.validate_email(sample_lead['email'])
        phone_result = await phone_validator.validate_phone(sample_lead['phone'])
        
        print(f"Email validation: {email_result.mx_status} / {email_result.smtp_status}")
        print(f"  Confidence: {email_result.confidence_score:.3f}")
        print(f"  Disposable: {'Yes' if email_result.is_disposable else 'No'}")
        
        print(f"Phone validation: {phone_result.line_type} / {phone_result.carrier}")
        print(f"  Confidence: {phone_result.confidence_score:.3f}")
        print(f"  DNC flagged: {'Yes' if phone_result.dnc_flag else 'No'}")
        print()
        
        # Step 2: Entity matching
        print("🔍 Step 2: Entity Matching")
        print("-" * 30)
        
        # Add some existing entities
        existing_entities = [
            EntityCandidate(
                entity_id="existing_001",
                entity_type="lead",
                text_fields={
                    "first_name": "Sarah",
                    "last_name": "Chen",
                    "email": "sarah.chen@microsoft.com",
                    "company": "Microsoft Corp",
                    "title": "Product Manager"
                },
                metadata={"source": "linkedin", "last_seen": "2024-01-15"}
            ),
            EntityCandidate(
                entity_id="existing_002",
                entity_type="lead",
                text_fields={
                    "first_name": "Sarah",
                    "last_name": "Chen",
                    "email": "sarah.chen@msft.com",
                    "company": "Microsoft Corporation",
                    "title": "Senior Product Manager"
                },
                metadata={"source": "website", "last_seen": "2024-01-20"}
            )
        ]
        
        for entity in existing_entities:
            entity_matcher.add_entity(entity)
        
        # Create query entity
        query_entity = EntityCandidate(
            entity_id="query_lead",
            entity_type="lead",
            text_fields=sample_lead,
            metadata={"source": "manual_entry", "timestamp": datetime.utcnow().isoformat()}
        )
        
        # Find matches
        matches = entity_matcher.find_matches(query_entity, min_similarity=0.5)
        
        print(f"Found {len(matches)} potential matches:")
        for i, match in enumerate(matches, 1):
            print(f"  {i}. {match.target_entity.entity_id}")
            print(f"     Similarity: {match.similarity_score:.3f}")
            print(f"     Match type: {match.match_type}")
            print(f"     Matched fields: {', '.join(match.matched_fields)}")
        print()
        
        # Step 3: Confidence scoring
        print("🎯 Step 3: Confidence Scoring")
        print("-" * 30)
        
        # Extract features for confidence scoring
        feature_extractor = confidence_scorer.feature_extractor
        
        # Email confidence features
        email_features = feature_extractor.extract_features(
            validation_result=email_result,
            entity_match=matches[0] if matches else None,
            source_metadata={"reliability": 0.9, "freshness": 0.8, "consistency": 0.85}
        )
        
        email_confidence = confidence_scorer.score_confidence(email_features, "email")
        
        print(f"Email confidence scoring:")
        print(f"  Overall quality: {email_features.overall_quality:.3f}")
        print(f"  Risk score: {email_features.risk_score:.3f}")
        print(f"  Confidence level: {email_confidence.confidence_level}")
        print(f"  Calibrated score: {email_confidence.calibrated_score:.3f}")
        print(f"  Production ready: {'✅ Yes' if email_confidence.is_high_confidence() else '❌ No'}")
        
        # Phone confidence features
        phone_features = feature_extractor.extract_features(
            validation_result=phone_result,
            entity_match=matches[0] if matches else None,
            source_metadata={"reliability": 0.8, "freshness": 0.7, "consistency": 0.75}
        )
        
        phone_confidence = confidence_scorer.score_confidence(phone_features, "phone")
        
        print(f"\nPhone confidence scoring:")
        print(f"  Overall quality: {phone_features.overall_quality:.3f}")
        print(f"  Risk score: {phone_features.risk_score:.3f}")
        print(f"  Confidence level: {phone_confidence.confidence_level}")
        print(f"  Calibrated score: {phone_confidence.calibrated_score:.3f}")
        print(f"  Production ready: {'✅ Yes' if phone_confidence.is_high_confidence() else '❌ No'}")
        
        # Overall lead quality
        print(f"\n🎯 Overall Lead Quality Assessment:")
        overall_confidence = (email_confidence.calibrated_score + phone_confidence.calibrated_score) / 2
        
        if overall_confidence >= 0.8:
            quality = "🟢 High Quality"
        elif overall_confidence >= 0.6:
            quality = "🟡 Medium Quality"
        else:
            quality = "🔴 Low Quality"
        
        print(f"  Combined confidence: {overall_confidence:.3f}")
        print(f"  Quality rating: {quality}")
        print(f"  Entity matches: {len(matches)}")
        print(f"  Validation status: {'✅ Passed' if email_result.is_valid_format and phone_result.is_valid else '❌ Failed'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Integration demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Main demo function."""
    print("🎯 CrokBot Phase 6 - Entity Resolution & Confidence Demo")
    print("=" * 70)
    print()
    
    # Run entity matching demo
    print("Starting entity matching demo...")
    entity_success = await demo_entity_matching()
    
    if entity_success:
        print("✅ Entity matching demo completed successfully!")
    else:
        print("❌ Entity matching demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run confidence scoring demo
    print("Starting confidence scoring demo...")
    confidence_success = await demo_confidence_scoring()
    
    if confidence_success:
        print("✅ Confidence scoring demo completed successfully!")
    else:
        print("❌ Confidence scoring demo failed!")
    
    print("\n" + "=" * 70 + "\n")
    
    # Run integration demo
    print("Starting integration demo...")
    integration_success = await demo_integration()
    
    if integration_success:
        print("✅ Integration demo completed successfully!")
    else:
        print("❌ Integration demo failed!")
    
    print("\n" + "=" * 70)
    
    # Summary
    all_success = entity_success and confidence_success and integration_success
    
    if all_success:
        print("🎉 All Phase 6 demos completed successfully!")
        print("\n🚀 The ML-powered entity resolution and confidence scoring system is ready!")
        print("\n🎯 Key capabilities demonstrated:")
        print("  ✅ Entity matching with sentence-transformers")
        print("  ✅ Confidence scoring with LightGBM + calibration")
        print("  ✅ Feature extraction and ML pipeline integration")
        print("  ✅ End-to-end lead quality assessment")
    else:
        print("⚠️  Some Phase 6 demos failed. Check the output above.")
    
    return all_success


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⏹️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
