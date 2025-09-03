#!/usr/bin/env python3
"""
Verification script for Phase 6 - Entity Resolution & Confidence.
"""

import os
import sys
from pathlib import Path

def check_file_exists(file_path: str, description: str) -> bool:
    """Check if a file exists and print status."""
    exists = os.path.exists(file_path)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {file_path}")
    return exists

def check_file_content(file_path: str, required_content: str, description: str) -> bool:
    """Check if a file contains required content."""
    try:
        with open(file_path, 'r') as f:
            content = f.read()
            if required_content in content:
                print(f"✅ {description}: {required_content}")
                return True
            else:
                print(f"❌ {description}: {required_content} not found")
                return False
    except FileNotFoundError:
        print(f"❌ {description}: File not found")
        return False

def main():
    """Main verification function."""
    print("🔍 Verifying Phase 6 - Entity Resolution & Confidence")
    print("=" * 60)
    
    checks_passed = 0
    total_checks = 0
    
    # Check ML package structure
    print("\n📦 ML Package Structure:")
    print("-" * 35)
    
    total_checks += 1
    if check_file_exists("packages/ml/__init__.py", "ML package init"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("packages/ml/entity_matcher.py", "Entity matcher module"):
        checks_passed += 1
    
    total_checks += 1
    if check_file_exists("packages/ml/confidence_scorer.py", "Confidence scorer module"):
        checks_passed += 1
    
    # Check demo script
    print("\n🎯 Demo Script:")
    print("-" * 20)
    
    total_checks += 1
    if check_file_exists("scripts/demo_phase6.py", "Phase 6 demo script"):
        checks_passed += 1
    
    # Check entity matching classes
    print("\n🔍 Entity Matching Classes:")
    print("-" * 35)
    
    try:
        with open("packages/ml/entity_matcher.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class EntityMatcher" in content:
            print("✅ EntityMatcher class found")
            checks_passed += 1
        else:
            print("❌ EntityMatcher class missing")
        
        total_checks += 1
        if "class EntityCandidate" in content:
            print("✅ EntityCandidate class found")
            checks_passed += 1
        else:
            print("❌ EntityCandidate class missing")
        
        total_checks += 1
        if "class EntityMatch" in content:
            print("✅ EntityMatch class found")
            checks_passed += 1
        else:
            print("❌ EntityMatch class missing")
        
        total_checks += 1
        if "SentenceTransformer" in content:
            print("✅ SentenceTransformer integration found")
            checks_passed += 1
        else:
            print("❌ SentenceTransformer integration missing")
            
    except FileNotFoundError:
        print("❌ Could not read entity_matcher.py for class check")
    
    # Check confidence scoring classes
    print("\n🎯 Confidence Scoring Classes:")
    print("-" * 40)
    
    try:
        with open("packages/ml/confidence_scorer.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "class ConfidenceScorer" in content:
            print("✅ ConfidenceScorer class found")
            checks_passed += 1
        else:
            print("❌ ConfidenceScorer class missing")
        
        total_checks += 1
        if "class ConfidenceScore" in content:
            print("✅ ConfidenceScore class found")
            checks_passed += 1
        else:
            print("❌ ConfidenceScore class missing")
        
        total_checks += 1
        if "class ScoringFeatures" in content:
            print("✅ ScoringFeatures class found")
            checks_passed += 1
        else:
            print("❌ ScoringFeatures class missing")
        
        total_checks += 1
        if "class FeatureExtractor" in content:
            print("✅ FeatureExtractor class found")
            checks_passed += 1
        else:
            print("❌ FeatureExtractor class missing")
        
        total_checks += 1
        if "lightgbm" in content:
            print("✅ LightGBM integration found")
            checks_passed += 1
        else:
            print("❌ LightGBM integration missing")
            
    except FileNotFoundError:
        print("❌ Could not read confidence_scorer.py for class check")
    
    # Check entity matching features
    print("\n🔍 Entity Matching Features:")
    print("-" * 35)
    
    try:
        with open("packages/ml/entity_matcher.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "find_matches" in content:
            print("✅ Entity matching method found")
            checks_passed += 1
        else:
            print("❌ Entity matching method missing")
        
        total_checks += 1
        if "batch_find_matches" in content:
            print("✅ Batch matching method found")
            checks_passed += 1
        else:
            print("❌ Batch matching method missing")
        
        total_checks += 1
        if "add_entity" in content:
            print("✅ Entity addition method found")
            checks_passed += 1
        else:
            print("❌ Entity addition method missing")
        
        total_checks += 1
        if "similarity_score" in content:
            print("✅ Similarity scoring found")
            checks_passed += 1
        else:
            print("❌ Similarity scoring missing")
        
        total_checks += 1
        if "cosine_similarity" in content:
            print("✅ Cosine similarity calculation found")
            checks_passed += 1
        else:
            print("❌ Cosine similarity calculation missing")
            
    except FileNotFoundError:
        print("❌ Could not read entity_matcher.py for features check")
    
    # Check confidence scoring features
    print("\n🎯 Confidence Scoring Features:")
    print("-" * 40)
    
    try:
        with open("packages/ml/confidence_scorer.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "score_confidence" in content:
            print("✅ Confidence scoring method found")
            checks_passed += 1
        else:
            print("❌ Confidence scoring method missing")
        
        total_checks += 1
        if "train_model" in content:
            print("✅ Model training method found")
            checks_passed += 1
        else:
            print("❌ Model training method missing")
        
        total_checks += 1
        if "extract_features" in content:
            print("✅ Feature extraction method found")
            checks_passed += 1
        else:
            print("❌ Feature extraction method missing")
        
        total_checks += 1
        if "CalibratedClassifierCV" in content:
            print("✅ Model calibration found")
            checks_passed += 1
        else:
            print("❌ Model calibration missing")
        
        total_checks += 1
        if "confidence_thresholds" in content:
            print("✅ Confidence thresholds found")
            checks_passed += 1
        else:
            print("❌ Confidence thresholds missing")
            
    except FileNotFoundError:
        print("❌ Could not read confidence_scorer.py for features check")
    
    # Check ML integration features
    print("\n🤖 ML Integration Features:")
    print("-" * 35)
    
    try:
        with open("packages/ml/entity_matcher.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "torch" in content:
            print("✅ PyTorch integration found")
            checks_passed += 1
        else:
            print("❌ PyTorch integration missing")
        
        total_checks += 1
        if "numpy" in content:
            print("✅ NumPy integration found")
            checks_passed += 1
        else:
            print("❌ NumPy integration missing")
            
    except FileNotFoundError:
        print("❌ Could not read entity_matcher.py for ML integration check")
    
    try:
        with open("packages/ml/confidence_scorer.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "sklearn" in content:
            print("✅ Scikit-learn integration found")
            checks_passed += 1
        else:
            print("❌ Scikit-learn integration missing")
        
        total_checks += 1
        if "StandardScaler" in content:
            print("✅ Feature scaling found")
            checks_passed += 1
        else:
            print("❌ Feature scaling missing")
            
    except FileNotFoundError:
        print("❌ Could not read confidence_scorer.py for ML integration check")
    
    # Check async implementation
    print("\n⚡ Async Implementation Check:")
    print("-" * 35)
    
    try:
        with open("packages/ml/entity_matcher.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found in entity matcher")
            checks_passed += 1
        else:
            print("❌ Async functions missing in entity matcher")
            
    except FileNotFoundError:
        print("❌ Could not read entity_matcher.py for async check")
    
    try:
        with open("packages/ml/confidence_scorer.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "async def" in content:
            print("✅ Async functions found in confidence scorer")
            checks_passed += 1
        else:
            print("❌ Async functions missing in confidence scorer")
            
    except FileNotFoundError:
        print("❌ Could not read confidence_scorer.py for async check")
    
    # Check demo script features
    print("\n🎯 Demo Script Features:")
    print("-" * 35)
    
    try:
        with open("scripts/demo_phase6.py", "r") as f:
            content = f.read()
            
        total_checks += 1
        if "demo_entity_matching" in content:
            print("✅ Entity matching demo found")
            checks_passed += 1
        else:
            print("❌ Entity matching demo missing")
        
        total_checks += 1
        if "demo_confidence_scoring" in content:
            print("✅ Confidence scoring demo found")
            checks_passed += 1
        else:
            print("❌ Confidence scoring demo missing")
        
        total_checks += 1
        if "demo_integration" in content:
            print("✅ Integration demo found")
            checks_passed += 1
        else:
            print("❌ Integration demo missing")
        
        total_checks += 1
        if "EntityCandidate" in content:
            print("✅ EntityCandidate usage found")
            checks_passed += 1
        else:
            print("❌ EntityCandidate usage missing")
        
        total_checks += 1
        if "ScoringFeatures" in content:
            print("✅ ScoringFeatures usage found")
            checks_passed += 1
        else:
            print("❌ ScoringFeatures usage missing")
            
    except FileNotFoundError:
        print("❌ Could not read demo_phase6.py for features check")
    
    # Summary
    print("\n" + "=" * 60)
    print(f"📊 Verification Summary: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 Phase 6 is COMPLETE and ready for Phase 7!")
        print("\n🎯 Next steps (Phase 7):")
        print("1. Export & routing implementation")
        print("2. ExportManager for CSV generation")
        print("3. Three required CSV formats (email_only, phone_only, email_phone)")
        print("4. File validation and row count verification")
        return True
    else:
        print("⚠️  Phase 6 is INCOMPLETE. Please fix the missing components.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
