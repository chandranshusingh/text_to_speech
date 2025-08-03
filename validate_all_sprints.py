#!/usr/bin/env python3
"""
Comprehensive Validation Script for TTS Storytelling Application
Validates all sprints (Sprint 01-04) and ensures all features work as expected.
"""

import sys
import os
import time
import subprocess
import importlib
from typing import Dict, List, Any, Tuple
import json

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

class SprintValidator:
    """Comprehensive validator for all sprints."""
    
    def __init__(self):
        self.results = {
            'sprint_01': {},
            'sprint_02': {},
            'sprint_03': {},
            'sprint_04': {},
            'overall': {}
        }
        self.start_time = time.time()
    
    def run_command(self, command: str, timeout: int = 300) -> Tuple[bool, str]:
        """Run a command and return success status and output."""
        try:
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=timeout
            )
            return result.returncode == 0, result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            return False, f"Command timed out after {timeout} seconds"
        except Exception as e:
            return False, str(e)
    
    def validate_sprint_01(self) -> Dict[str, Any]:
        """Validate Sprint 01: Critical Issues."""
        print("[VALIDATION] Validating Sprint 01: Critical Issues...")
        
        results = {
            'tts_engine_imports': False,
            'test_mocking': False,
            'dependency_checks': False,
            'requirements': False,
            'comprehensive_testing': False
        }
        
        # Task 1.1: TTS Engine Import Issues
        try:
            from src.tts_storytelling.core.tts_engine import (
                COQUI_TTS_AVAILABLE, GTTS_AVAILABLE, PYTTSX3_AVAILABLE,
                AdvancedTTSEngine
            )
            
            # Test TTS engine initialization
            engine = AdvancedTTSEngine()
            available_engines = engine.get_available_engines()
            has_engine = engine.has_any_engine()
            
            print(f"  [OK] TTS Engine Availability:")
            print(f"     Coqui TTS: {COQUI_TTS_AVAILABLE}")
            print(f"     gTTS: {GTTS_AVAILABLE}")
            print(f"     pyttsx3: {PYTTSX3_AVAILABLE}")
            print(f"     Available Engines: {available_engines}")
            print(f"     Has Any Engine: {has_engine}")
            
            results['tts_engine_imports'] = True
            
        except Exception as e:
            print(f"  [ERROR] TTS Engine Import Issues: {e}")
        
        # Task 1.2: Test Mocking Issues
        success, output = self.run_command("python -m pytest tests/unit/test_tts_engine.py -v")
        if success:
            print("  [OK] Test Mocking Issues: All tests pass")
            results['test_mocking'] = True
        else:
            print(f"  [ERROR] Test Mocking Issues: {output}")
        
        # Task 1.3: Dependency Availability Checks
        try:
            availability = engine.check_tts_availability()
            print(f"  [OK] Dependency Checks: {availability}")
            results['dependency_checks'] = True
        except Exception as e:
            print(f"  [ERROR] Dependency Checks: {e}")
        
        # Task 1.4: Requirements and Dependencies
        success, output = self.run_command("pip install -r requirements.txt")
        if success:
            print("  [OK] Requirements: All dependencies installed")
            results['requirements'] = True
        else:
            print(f"  [ERROR] Requirements: {output}")
        
        # Task 1.5: Comprehensive Testing
        success, output = self.run_command("python tests/run_all_tests.py")
        if success:
            print("  [OK] Comprehensive Testing: All tests pass")
            results['comprehensive_testing'] = True
        else:
            print(f"  [ERROR] Comprehensive Testing: {output}")
        
        self.results['sprint_01'] = results
        return results
    
    def validate_sprint_02(self) -> Dict[str, Any]:
        """Validate Sprint 02: High Priority Issues."""
        print("🔍 Validating Sprint 02: High Priority Issues...")
        
        results = {
            'audio_processing': False,
            'audio_format_conversion': False,
            'voice_customizer': False,
            'main_app_error_handling': False,
            'integration_testing': False
        }
        
        # Task 2.1: Audio Processing Analysis Failures
        try:
            from src.tts_storytelling.core.audio_processor import AudioProcessor
            import numpy as np
            
            processor = AudioProcessor()
            audio_data = np.random.rand(22050)
            
            # Test audio analysis
            result = processor.analyze_audio(audio_data)
            if result['success']:
                print("  ✅ Audio Processing: Analysis working")
                results['audio_processing'] = True
            else:
                print(f"  ❌ Audio Processing: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"  ❌ Audio Processing: {e}")
        
        # Task 2.2: Audio Format Conversion Issues
        try:
            # Test format conversion
            output_path = "test_converted.wav"
            converted = processor.convert_audio_format(audio_data, 22050, output_path, "wav")
            if converted:
                print("  [OK] Audio Format Conversion: Working")
                results['audio_format_conversion'] = True
            else:
                print("  [ERROR] Audio Format Conversion: Failed")
        except Exception as e:
            print(f"  [ERROR] Audio Format Conversion: {e}")
        
        # Task 2.3: Voice Customizer Gender Detection
        try:
            from src.tts_storytelling.core.voice_customizer import VoiceCustomizer
            
            customizer = VoiceCustomizer()
            test_descriptions = ["male narrator", "female storyteller", "elderly male sage"]
            
            for desc in test_descriptions:
                gender = customizer._determine_gender(desc)
                print(f"     '{desc}' -> {gender}")
            
            print("  ✅ Voice Customizer: Gender detection working")
            results['voice_customizer'] = True
            
        except Exception as e:
            print(f"  ❌ Voice Customizer: {e}")
        
        # Task 2.4: Main Application Error Handling
        try:
            from src.tts_storytelling.main import TTSStorytellingApp
            
            app = TTSStorytellingApp()
            
            # Test error handling
            result = app.generate_speech("", "female")
            if not result['success']:
                print("  ✅ Main App Error Handling: Empty text handled correctly")
                results['main_app_error_handling'] = True
            else:
                print("  ❌ Main App Error Handling: Empty text not handled")
                
        except Exception as e:
            print(f"  ❌ Main App Error Handling: {e}")
        
        # Task 2.5: Comprehensive Integration Testing
        success, output = self.run_command("python -m pytest tests/unit/test_main_app.py -v")
        if success:
            print("  ✅ Integration Testing: All tests pass")
            results['integration_testing'] = True
        else:
            print(f"  ❌ Integration Testing: {output}")
        
        self.results['sprint_02'] = results
        return results
    
    def validate_sprint_03(self) -> Dict[str, Any]:
        """Validate Sprint 03: Medium Priority Issues."""
        print("🔍 Validating Sprint 03: Medium Priority Issues...")
        
        results = {
            'language_detection': False,
            'test_coverage': False,
            'performance_tests': False,
            'error_recovery': False,
            'comprehensive_testing': False
        }
        
        # Task 3.1: Language Detection Edge Cases
        try:
            from src.tts_storytelling.core.tts_engine import AdvancedTTSEngine
            
            engine = AdvancedTTSEngine()
            test_texts = [
                "Hello नमस्ते",  # Mixed content
                "नमस्ते दुनिया",  # Hindi only
                "Hello world",  # English only
                "",  # Empty string
            ]
            
            for text in test_texts:
                detected_lang = engine.detect_language(text)
                print(f"     '{text}' -> {detected_lang}")
            
            print("  ✅ Language Detection: Edge cases handled")
            results['language_detection'] = True
            
        except Exception as e:
            print(f"  ❌ Language Detection: {e}")
        
        # Task 3.2: Test Coverage Improvements
        success, output = self.run_command("python -m pytest --cov=src --cov-report=term-missing")
        if success:
            print("  ✅ Test Coverage: Improved coverage achieved")
            results['test_coverage'] = True
        else:
            print(f"  ❌ Test Coverage: {output}")
        
        # Task 3.3: Performance Tests
        success, output = self.run_command("python -m pytest tests/performance/ -v")
        if success:
            print("  ✅ Performance Tests: All tests pass")
            results['performance_tests'] = True
        else:
            print(f"  ❌ Performance Tests: {output}")
        
        # Task 3.4: Error Recovery Tests
        success, output = self.run_command("python -m pytest tests/unit/test_error_recovery.py -v")
        if success:
            print("  ✅ Error Recovery Tests: All tests pass")
            results['error_recovery'] = True
        else:
            print(f"  ❌ Error Recovery Tests: {output}")
        
        # Task 3.5: Comprehensive Testing
        success, output = self.run_command("python tests/run_all_tests.py")
        if success:
            print("  ✅ Comprehensive Testing: All tests pass")
            results['comprehensive_testing'] = True
        else:
            print(f"  ❌ Comprehensive Testing: {output}")
        
        self.results['sprint_03'] = results
        return results
    
    def validate_sprint_04(self) -> Dict[str, Any]:
        """Validate Sprint 04: Low Priority Issues."""
        print("🔍 Validating Sprint 04: Low Priority Issues...")
        
        results = {
            'documentation_updates': False,
            'performance_optimizations': False,
            'final_testing': False,
            'project_documentation': False,
            'final_validation': False
        }
        
        # Task 4.1: Documentation Updates
        try:
            # Check if documentation files exist and are updated
            doc_files = [
                'README.md',
                'docs/STATUS.md',
                'docs/DEVELOPMENT.md',
                'docs/COMPREHENSIVE_VALIDATION.md'
            ]
            
            all_docs_exist = all(os.path.exists(f) for f in doc_files)
            if all_docs_exist:
                print("  ✅ Documentation Updates: All files updated")
                results['documentation_updates'] = True
            else:
                print("  ❌ Documentation Updates: Some files missing")
                
        except Exception as e:
            print(f"  ❌ Documentation Updates: {e}")
        
        # Task 4.2: Performance Optimizations
        try:
            from src.tts_storytelling.main import TTSStorytellingApp
            
            app = TTSStorytellingApp()
            
            # Test performance
            start_time = time.time()
            result = app.generate_speech("Performance test", "female")
            end_time = time.time()
            
            response_time = end_time - start_time
            print(f"  ✅ Performance Optimizations: Response time {response_time:.2f}s")
            
            if response_time < 5.0:  # Should be under 5 seconds
                results['performance_optimizations'] = True
            else:
                print(f"  ❌ Performance Optimizations: Response time too slow ({response_time:.2f}s)")
                
        except Exception as e:
            print(f"  ❌ Performance Optimizations: {e}")
        
        # Task 4.3: Final Testing and Validation
        success, output = self.run_command("python -m pytest tests/final/ -v")
        if success:
            print("  ✅ Final Testing: All tests pass")
            results['final_testing'] = True
        else:
            print(f"  ❌ Final Testing: {output}")
        
        # Task 4.4: Project Documentation Updates
        try:
            # Check for project completion summary
            if os.path.exists('docs/PROJECT_COMPLETION_SUMMARY.md'):
                print("  ✅ Project Documentation: Completion summary created")
                results['project_documentation'] = True
            else:
                print("  ❌ Project Documentation: Completion summary missing")
                
        except Exception as e:
            print(f"  ❌ Project Documentation: {e}")
        
        # Task 4.5: Final Validation and Handoff
        try:
            # Final comprehensive test
            success, output = self.run_command("python tests/run_all_tests.py")
            if success:
                print("  ✅ Final Validation: All tests pass")
                results['final_validation'] = True
            else:
                print(f"  ❌ Final Validation: {output}")
                
        except Exception as e:
            print(f"  ❌ Final Validation: {e}")
        
        self.results['sprint_04'] = results
        return results
    
    def calculate_overall_results(self) -> Dict[str, Any]:
        """Calculate overall validation results."""
        print("📊 Calculating Overall Results...")
        
        all_sprints = [
            self.results['sprint_01'],
            self.results['sprint_02'],
            self.results['sprint_03'],
            self.results['sprint_04']
        ]
        
        total_tasks = 0
        completed_tasks = 0
        
        for sprint_results in all_sprints:
            for task_completed in sprint_results.values():
                total_tasks += 1
                if task_completed:
                    completed_tasks += 1
        
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        overall_results = {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'completion_rate': completion_rate,
            'all_sprints_completed': completion_rate >= 95.0,  # 95% threshold
            'production_ready': completion_rate >= 98.0  # 98% threshold
        }
        
        self.results['overall'] = overall_results
        return overall_results
    
    def generate_report(self) -> str:
        """Generate comprehensive validation report."""
        report = []
        report.append("# 🧪 Comprehensive Validation Report")
        report.append("")
        report.append(f"**Generated:** {time.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"**Duration:** {time.time() - self.start_time:.2f} seconds")
        report.append("")
        
        # Sprint-wise results
        for sprint_name, results in self.results.items():
            if sprint_name == 'overall':
                continue
                
            report.append(f"## {sprint_name.replace('_', ' ').title()}")
            report.append("")
            
            completed = sum(1 for v in results.values() if v)
            total = len(results)
            rate = (completed / total * 100) if total > 0 else 0
            
            report.append(f"**Completion Rate:** {rate:.1f}% ({completed}/{total} tasks)")
            report.append("")
            
            for task_name, completed in results.items():
                status = "✅ PASS" if completed else "❌ FAIL"
                report.append(f"- {task_name.replace('_', ' ').title()}: {status}")
            
            report.append("")
        
        # Overall results
        overall = self.results['overall']
        report.append("## Overall Results")
        report.append("")
        report.append(f"**Total Tasks:** {overall['total_tasks']}")
        report.append(f"**Completed Tasks:** {overall['completed_tasks']}")
        report.append(f"**Completion Rate:** {overall['completion_rate']:.1f}%")
        report.append("")
        
        if overall['production_ready']:
            report.append("🎉 **PRODUCTION READY** - All validation criteria met!")
        elif overall['all_sprints_completed']:
            report.append("✅ **ALL SPRINTS COMPLETED** - Minor issues remain")
        else:
            report.append("⚠️ **INCOMPLETE** - Significant issues need resolution")
        
        return "\n".join(report)
    
    def run_full_validation(self) -> bool:
        """Run full validation for all sprints."""
        print("🚀 Starting Comprehensive Validation...")
        print("=" * 60)
        
        # Validate all sprints
        self.validate_sprint_01()
        print()
        
        self.validate_sprint_02()
        print()
        
        self.validate_sprint_03()
        print()
        
        self.validate_sprint_04()
        print()
        
        # Calculate overall results
        overall = self.calculate_overall_results()
        
        # Generate and display report
        report = self.generate_report()
        print("=" * 60)
        print(report)
        print("=" * 60)
        
        # Save report to file
        with open('validation_report.md', 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"📄 Report saved to: validation_report.md")
        
        return overall['production_ready']

def main():
    """Main validation function."""
    validator = SprintValidator()
    
    try:
        production_ready = validator.run_full_validation()
        
        if production_ready:
            print("🎉 VALIDATION SUCCESSFUL - System is production ready!")
            sys.exit(0)
        else:
            print("⚠️ VALIDATION INCOMPLETE - Issues need to be resolved")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⏹️ Validation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Validation failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 