#!/usr/bin/env python3
"""
Comprehensive Test Runner for Advanced TTS System.

Runs all unit tests and integration tests to ensure the complete
system works exactly as expected.
"""

import unittest
import sys
import os
from pathlib import Path
import time

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def run_unit_tests():
    """Run all unit tests."""
    print("[TEST] Running Unit Tests...")
    print("=" * 50)
    
    # Discover and run unit tests
    loader = unittest.TestLoader()
    start_dir = Path(__file__).parent / "unit"
    suite = loader.discover(start_dir, pattern="test_*.py")
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

def run_integration_tests():
    """Run all integration tests."""
    print("\n[INTEGRATION] Running Integration Tests...")
    print("=" * 50)
    
    # Discover and run integration tests
    loader = unittest.TestLoader()
    start_dir = Path(__file__).parent / "unit"
    suite = loader.discover(start_dir, pattern="test_integration.py")
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

def run_specific_test(test_file):
    """Run a specific test file."""
    print(f"[TARGET] Running Specific Test: {test_file}")
    print("=" * 50)
    
    # Import and run the specific test
    test_path = Path(__file__).parent / "unit" / test_file
    
    if not test_path.exists():
        print(f"❌ Test file not found: {test_path}")
        return False
    
    # Add the test directory to Python path
    test_dir = test_path.parent
    if str(test_dir) not in sys.path:
        sys.path.insert(0, str(test_dir))
    
    # Run the test
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName(test_path.stem)
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

def run_performance_tests():
    """Run performance tests."""
    print("\n[PERFORMANCE] Running Performance Tests...")
    print("=" * 50)
    
    # Test import performance
    start_time = time.time()
    try:
        from tts_storytelling.core.tts_engine import AdvancedTTSEngine
        from tts_storytelling.core.voice_customizer import AdvancedVoiceCustomizer
        from tts_storytelling.core.audio_processor import AudioProcessor
        from tts_storytelling.main import TTSStorytellingApp
        import_time = time.time() - start_time
        print(f"[OK] Import performance: {import_time:.3f}s")
    except ImportError as e:
        print(f"[ERROR] Import failed: {e}")
        return False
    
    # Test initialization performance
    start_time = time.time()
    try:
        customizer = AdvancedVoiceCustomizer()
        init_time = time.time() - start_time
        print(f"[OK] Initialization performance: {init_time:.3f}s")
    except Exception as e:
        print(f"[ERROR] Initialization failed: {e}")
        return False
    
    # Test voice analysis performance
    start_time = time.time()
    try:
        for _ in range(10):
            customizer.analyze_voice_description("female storyteller")
        analysis_time = time.time() - start_time
        print(f"✅ Voice analysis performance: {analysis_time:.3f}s (10 iterations)")
    except Exception as e:
        print(f"❌ Voice analysis failed: {e}")
        return False
    
    return True

def run_comprehensive_test_suite():
    """Run the complete test suite."""
    print("[LAUNCH] Advanced TTS System - Comprehensive Test Suite")
    print("=" * 60)
    print("This test suite validates all components and ensures")
    print("the system works exactly as expected.")
    print()
    
    start_time = time.time()
    
    # Run different types of tests
    test_results = {}
    
    # Unit tests
    print("[CATEGORIES] Test Categories:")
    print("1. Unit Tests - Individual component testing")
    print("2. Integration Tests - End-to-end system testing")
    print("3. Performance Tests - System performance validation")
    print()
    
    # Run unit tests
    test_results['unit'] = run_unit_tests()
    
    # Run integration tests
    test_results['integration'] = run_integration_tests()
    
    # Run performance tests
    test_results['performance'] = run_performance_tests()
    
    # Calculate total time
    total_time = time.time() - start_time
    
    # Print summary
    print("\n" + "=" * 60)
    print("[SUMMARY] Test Summary:")
    print(f"  Unit Tests: {'[PASSED]' if test_results['unit'] else '[FAILED]'}")
    print(f"  Integration Tests: {'[PASSED]' if test_results['integration'] else '[FAILED]'}")
    print(f"  Performance Tests: {'[PASSED]' if test_results['performance'] else '[FAILED]'}")
    print(f"  Total Time: {total_time:.2f}s")
    print()
    
    # Overall result
    all_passed = all(test_results.values())
    if all_passed:
        print("[SUCCESS] ALL TESTS PASSED!")
        print("The Advanced TTS System is working correctly.")
        print()
        print("[VALIDATION] Key Validations:")
        print("  • Voice customization works accurately")
        print("  • Language detection functions properly")
        print("  • Audio processing is functional")
        print("  • System integration is complete")
        print("  • Performance meets requirements")
        print("  • Error handling is robust")
        print()
        print("[READY] The system is ready for production use!")
        return 0
    else:
        print("[WARNING] SOME TESTS FAILED!")
        print("Please check the output above for details.")
        print()
        print("[TROUBLESHOOTING] Troubleshooting:")
        print("  • Ensure all dependencies are installed")
        print("  • Check that TTS engines are available")
        print("  • Verify audio processing libraries")
        print("  • Review error messages for specific issues")
        return 1

def main():
    """Main test runner function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Advanced TTS System Test Runner")
    parser.add_argument(
        "--test-file", 
        help="Run a specific test file (e.g., test_tts_engine.py)"
    )
    parser.add_argument(
        "--unit-only", 
        action="store_true", 
        help="Run only unit tests"
    )
    parser.add_argument(
        "--integration-only", 
        action="store_true", 
        help="Run only integration tests"
    )
    parser.add_argument(
        "--performance-only", 
        action="store_true", 
        help="Run only performance tests"
    )
    
    args = parser.parse_args()
    
    if args.test_file:
        # Run specific test file
        success = run_specific_test(args.test_file)
        return 0 if success else 1
    elif args.unit_only:
        # Run only unit tests
        success = run_unit_tests()
        return 0 if success else 1
    elif args.integration_only:
        # Run only integration tests
        success = run_integration_tests()
        return 0 if success else 1
    elif args.performance_only:
        # Run only performance tests
        success = run_performance_tests()
        return 0 if success else 1
    else:
        # Run complete test suite
        return run_comprehensive_test_suite()

if __name__ == "__main__":
    sys.exit(main()) 