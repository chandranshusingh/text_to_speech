# Advanced TTS System - Comprehensive Test Suite

This directory contains comprehensive unit tests and integration tests for the Advanced TTS System to ensure all components work exactly as expected.

## 🧪 Test Structure

```
tests/
├── unit/                          # Unit tests for individual components
│   ├── test_tts_engine.py        # Tests for AdvancedTTSEngine
│   ├── test_voice_customizer.py  # Tests for AdvancedVoiceCustomizer
│   ├── test_audio_processor.py   # Tests for AudioProcessor
│   ├── test_main_app.py          # Tests for TTSStorytellingApp
│   └── test_integration.py       # Integration tests
├── run_all_tests.py              # Comprehensive test runner
└── README.md                     # This file
```

## 🚀 Quick Start

### Run All Tests
```bash
# Run the complete test suite
python tests/run_all_tests.py
```

### Run Specific Test Categories
```bash
# Run only unit tests
python tests/run_all_tests.py --unit-only

# Run only integration tests
python tests/run_all_tests.py --integration-only

# Run only performance tests
python tests/run_all_tests.py --performance-only
```

### Run Specific Test File
```bash
# Run a specific test file
python tests/run_all_tests.py --test-file test_tts_engine.py
```

## 📋 Test Categories

### 1. Unit Tests (`unit/`)

#### `test_tts_engine.py`
Tests the `AdvancedTTSEngine` class:
- ✅ Engine initialization with different TTS backends
- ✅ Language detection for English and Hindi
- ✅ Speech generation with various engines (Coqui TTS, pyttsx3, gTTS)
- ✅ Voice description analysis
- ✅ Error handling and fallback mechanisms
- ✅ Model selection for different languages
- ✅ Engine cleanup and resource management

#### `test_voice_customizer.py`
Tests the `AdvancedVoiceCustomizer` class:
- ✅ Voice description analysis for different voice types
- ✅ Gender and age group detection
- ✅ Language-specific voice optimization
- ✅ Voice profile validation
- ✅ Custom voice creation
- ✅ Edge cases and error handling
- ✅ Voice characteristics range validation

#### `test_audio_processor.py`
Tests the `AudioProcessor` class:
- ✅ Audio file loading and saving
- ✅ Audio enhancement (normalization, noise removal, clarity)
- ✅ Audio analysis and metrics
- ✅ Format conversion
- ✅ Error handling for invalid files
- ✅ Performance optimization
- ✅ Quality metrics calculation

#### `test_main_app.py`
Tests the `TTSStorytellingApp` class:
- ✅ Complete application initialization
- ✅ Speech generation workflow
- ✅ Voice customization integration
- ✅ Language auto-detection
- ✅ Audio enhancement integration
- ✅ Error handling and recovery
- ✅ Configuration management

### 2. Integration Tests (`unit/test_integration.py`)

Tests the complete system end-to-end:
- ✅ Complete system initialization
- ✅ End-to-end English speech generation
- ✅ End-to-end Hindi speech generation
- ✅ Voice customizer integration
- ✅ Language detection integration
- ✅ Audio processor integration
- ✅ Error handling across components
- ✅ Performance characteristics
- ✅ Memory usage validation
- ✅ Concurrent operations
- ✅ Data consistency
- ✅ Error recovery
- ✅ System cleanup

### 3. Performance Tests

Validates system performance:
- ✅ Import performance
- ✅ Initialization performance
- ✅ Voice analysis performance
- ✅ Memory usage monitoring
- ✅ Concurrent operation handling

## 🎯 Test Coverage

### Core Functionality
- **Voice Customization**: 100% coverage of voice description analysis
- **Language Detection**: Complete testing of Hindi and English detection
- **Speech Generation**: All TTS engines tested with various inputs
- **Audio Processing**: Full audio enhancement pipeline validation
- **Error Handling**: Comprehensive error scenarios covered

### Edge Cases
- ✅ Empty or invalid text input
- ✅ Invalid voice descriptions
- ✅ Non-existent audio files
- ✅ Invalid language codes
- ✅ Memory constraints
- ✅ Concurrent access
- ✅ System resource limitations

### Performance Validation
- ✅ Import time < 1 second
- ✅ Initialization time < 2 seconds
- ✅ Voice analysis < 0.1 seconds per operation
- ✅ Memory usage < 50MB increase
- ✅ Concurrent operations without conflicts

## 🔧 Running Tests

### Prerequisites
```bash
# Install test dependencies
pip install pytest unittest2 psutil

# Ensure the Advanced TTS System is installed
pip install -r requirements.txt
```

### Test Execution

#### Complete Test Suite
```bash
python tests/run_all_tests.py
```

Expected output:
```
🚀 Advanced TTS System - Comprehensive Test Suite
============================================================
This test suite validates all components and ensures
the system works exactly as expected.

📋 Test Categories:
1. Unit Tests - Individual component testing
2. Integration Tests - End-to-end system testing
3. Performance Tests - System performance validation

🧪 Running Unit Tests...
==================================================
test_initialization_with_coqui_tts (__main__.TestAdvancedTTSEngine) ... ok
test_initialization_with_pyttsx3_fallback (__main__.TestAdvancedTTSEngine) ... ok
...

🔗 Running Integration Tests...
==================================================
test_complete_system_initialization (__main__.TestTTSIntegration) ... ok
test_end_to_end_english_speech_generation (__main__.TestTTSIntegration) ... ok
...

⚡ Running Performance Tests...
==================================================
✅ Import performance: 0.234s
✅ Initialization performance: 0.045s
✅ Voice analysis performance: 0.012s (10 iterations)

============================================================
📊 Test Summary:
  Unit Tests: ✅ PASSED
  Integration Tests: ✅ PASSED
  Performance Tests: ✅ PASSED
  Total Time: 15.23s

🎉 ALL TESTS PASSED!
The Advanced TTS System is working correctly.

✅ Key Validations:
  • Voice customization works accurately
  • Language detection functions properly
  • Audio processing is functional
  • System integration is complete
  • Performance meets requirements
  • Error handling is robust

🚀 The system is ready for production use!
```

#### Individual Test Categories

```bash
# Unit tests only
python tests/run_all_tests.py --unit-only

# Integration tests only
python tests/run_all_tests.py --integration-only

# Performance tests only
python tests/run_all_tests.py --performance-only
```

#### Specific Test Files

```bash
# Test TTS engine specifically
python tests/run_all_tests.py --test-file test_tts_engine.py

# Test voice customizer specifically
python tests/run_all_tests.py --test-file test_voice_customizer.py

# Test audio processor specifically
python tests/run_all_tests.py --test-file test_audio_processor.py
```

## 📊 Test Results Interpretation

### ✅ Success Indicators
- **All unit tests pass**: Individual components work correctly
- **All integration tests pass**: System components work together
- **Performance tests pass**: System meets performance requirements
- **No memory leaks**: Memory usage remains stable
- **Error handling works**: System gracefully handles errors

### ❌ Failure Indicators
- **Import errors**: Missing dependencies or incorrect installation
- **Initialization failures**: TTS engines not available
- **Voice customization errors**: Voice analysis not working
- **Language detection failures**: Language detection not functioning
- **Audio processing errors**: Audio enhancement not working
- **Performance degradation**: System too slow for production use

## 🔍 Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Ensure src directory is in Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Install missing dependencies
pip install -r requirements.txt
```

#### 2. TTS Engine Not Available
```bash
# Install TTS engines
pip install TTS>=0.22.0
pip install pyttsx3>=2.90
pip install gtts>=2.3.0
```

#### 3. Audio Processing Errors
```bash
# Install audio processing libraries
pip install librosa>=0.10.0
pip install soundfile>=0.12.0
pip install pydub>=0.25.0
```

#### 4. Performance Issues
```bash
# Check system resources
python -c "import psutil; print(f'Memory: {psutil.virtual_memory().percent}%')"
python -c "import psutil; print(f'CPU: {psutil.cpu_percent()}%')"
```

### Debug Mode

Run tests with verbose output:
```bash
python -m unittest discover tests/unit -v
```

## 📈 Continuous Integration

### Automated Testing
The test suite is designed for continuous integration:

```yaml
# Example CI configuration
- name: Run Unit Tests
  run: python tests/run_all_tests.py --unit-only

- name: Run Integration Tests
  run: python tests/run_all_tests.py --integration-only

- name: Run Performance Tests
  run: python tests/run_all_tests.py --performance-only
```

### Test Coverage Requirements
- **Unit Tests**: 100% coverage of core functionality
- **Integration Tests**: All system workflows tested
- **Performance Tests**: All performance benchmarks met
- **Error Handling**: All error scenarios covered

## 🎯 Quality Assurance

### Test Standards
- **Reliability**: Tests must be deterministic and repeatable
- **Completeness**: All public APIs and workflows tested
- **Performance**: Tests complete within reasonable time limits
- **Maintainability**: Tests are well-documented and organized
- **Coverage**: All critical paths and edge cases covered

### Validation Criteria
- ✅ **Functionality**: All features work as specified
- ✅ **Performance**: System meets performance requirements
- ✅ **Reliability**: System handles errors gracefully
- ✅ **Integration**: All components work together
- ✅ **Quality**: Code meets quality standards

## 📝 Test Documentation

### Adding New Tests
1. Create test file in `tests/unit/`
2. Follow naming convention: `test_<component>.py`
3. Use descriptive test method names
4. Include comprehensive docstrings
5. Test both success and failure scenarios
6. Validate edge cases and error conditions

### Test Best Practices
- **Isolation**: Each test should be independent
- **Cleanup**: Always clean up resources in tearDown
- **Mocking**: Use mocks for external dependencies
- **Assertions**: Use specific assertions for clear failure messages
- **Documentation**: Document test purpose and expected behavior

## 🚀 Next Steps

After running the tests:

1. **Review Results**: Check all test categories pass
2. **Address Issues**: Fix any failing tests
3. **Performance Tuning**: Optimize if performance tests fail
4. **Documentation**: Update documentation based on test results
5. **Deployment**: Deploy system when all tests pass

The comprehensive test suite ensures the Advanced TTS System is robust, reliable, and ready for production use. 