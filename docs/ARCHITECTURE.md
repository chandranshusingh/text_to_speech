# 🏗️ Technical Architecture - TTS Storytelling Application

**Last Updated:** 2025-02-08  
**Architecture Version:** 2.0.0

---

## 📋 **Table of Contents**

### **🎯 Quick Navigation**
- [Executive Summary](#executive-summary)
- [High-Level Architecture](#high-level-architecture)
- [SOLID Principles Implementation](#solid-principles-implementation)
- [Component Architecture](#component-architecture)

### **📁 Detailed Sections**
- [Key Architectural Principles](#key-architectural-principles)
- [System Overview](#system-overview)
- [Data Flow Architecture](#data-flow-architecture)
- [Single Responsibility Principle (SRP)](#1-single-responsibility-principle-srp)
- [Open/Closed Principle (OCP)](#2-openclosed-principle-ocp)
- [Liskov Substitution Principle (LSP)](#3-liskov-substitution-principle-lsp)
- [Interface Segregation Principle (ISP)](#4-interface-segregation-principle-isp)
- [Dependency Inversion Principle (DIP)](#5-dependency-inversion-principle-dip)
- [Presentation Layer](#presentation-layer)
- [FastAPI Web Interface](#fastapi-web-interface)
- [CLI Interface](#cli-interface)

---

## 🎯 **Executive Summary** {#executive-summary}

The TTS Storytelling Application follows a **Service-Oriented Architecture (SOA)** with clear separation of concerns, implementing SOLID principles throughout. The system is designed for scalability, maintainability, and extensibility, with comprehensive testing and monitoring capabilities.

### **Key Architectural Principles:** {#key-architectural-principles}
- **SOLID Principles**: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion
- **Modularity**: Clear separation of concerns with well-defined interfaces
- **Scalability**: Asynchronous processing and concurrent request handling
- **Security**: Comprehensive input validation and secure API design
- **Observability**: Health checks, metrics, and structured logging

---

## 🏗️ **High-Level Architecture** {#high-level-architecture}

### **System Overview** {#system-overview}
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Presentation  │    │   Application   │    │     Domain      │
│     Layer       │    │     Layer       │    │     Layer       │
├─────────────────┤    ├─────────────────┤    ├─────────────────┤
│ • FastAPI Web   │    │ • TTSOrchestrator│   │ • BaseTTSEngine │
│ • CLI Interface │    │ • VoiceManager  │    │ • CoquiTTSEngine│
│ • Static Files  │    │ • AudioProcessor│    │ • VoiceCustomizer│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Infrastructure │
                    │     Layer       │
                    ├─────────────────┤
                    │ • Configuration │
                    │ • Logging       │
                    │ • Monitoring    │
                    │ • Testing       │
                    └─────────────────┘
```

### **Data Flow Architecture** {#data-flow-architecture}
```
User Request → FastAPI → Main App → TTS Engine → Audio Processor → Voice Customizer → Output File
```

---

## 🎯 **SOLID Principles Implementation** {#solid-principles-implementation}

### **1. Single Responsibility Principle (SRP)** {#1-single-responsibility-principle-srp}

Each class has a single, well-defined responsibility:

```python
# ✅ GOOD: Single responsibility
class TTSOrchestrator:
    """Orchestrates speech generation workflow."""
    def generate_speech(self, text: str, voice_params: Dict) -> Dict:
        # Only handles orchestration logic
        pass

class VoiceManager:
    """Manages voice profiles and customization."""
    def create_voice_profile(self, params: Dict) -> VoiceProfile:
        # Only handles voice management
        pass

class AudioProcessor:
    """Processes and analyzes audio files."""
    def analyze_audio(self, audio_data: np.ndarray) -> Dict:
        # Only handles audio processing
        pass
```

### **2. Open/Closed Principle (OCP)** {#2-openclosed-principle-ocp}

System is open for extension, closed for modification:

```python
# ✅ GOOD: Open for extension
class BaseTTSEngine(ABC):
    """Abstract base class for TTS engines."""
    
    @abstractmethod
    def generate_speech(self, text: str, **kwargs) -> Dict[str, Any]:
        pass

class CoquiTTSEngine(BaseTTSEngine):
    """Concrete implementation for Coqui TTS."""
    def generate_speech(self, text: str, **kwargs) -> Dict[str, Any]:
        # Implementation specific to Coqui TTS
        pass

class GTTSEngine(BaseTTSEngine):
    """Concrete implementation for Google TTS."""
    def generate_speech(self, text: str, **kwargs) -> Dict[str, Any]:
        # Implementation specific to Google TTS
        pass
```

### **3. Liskov Substitution Principle (LSP)** {#3-liskov-substitution-principle-lsp}

Derived classes can be substituted for their base classes:

```python
# ✅ GOOD: Liskov substitution
def process_tts_request(engine: BaseTTSEngine, text: str) -> Dict:
    """Process TTS request with any engine implementation."""
    return engine.generate_speech(text)

# All these work interchangeably:
coqui_engine = CoquiTTSEngine()
gtts_engine = GTTSEngine()
pyttsx3_engine = Pyttsx3Engine()

result1 = process_tts_request(coqui_engine, "Hello")
result2 = process_tts_request(gtts_engine, "Hello")
result3 = process_tts_request(pyttsx3_engine, "Hello")
```

### **4. Interface Segregation Principle (ISP)** {#4-interface-segregation-principle-isp}

Clients depend only on interfaces they use:

```python
# ✅ GOOD: Interface segregation
class AudioAnalyzer(Protocol):
    """Interface for audio analysis."""
    def analyze_audio(self, audio_data: np.ndarray) -> Dict[str, Any]:
        ...

class AudioEnhancer(Protocol):
    """Interface for audio enhancement."""
    def enhance_audio(self, audio_data: np.ndarray) -> np.ndarray:
        ...

class AudioProcessor:
    """Implements both interfaces."""
    def analyze_audio(self, audio_data: np.ndarray) -> Dict[str, Any]:
        # Analysis implementation
        pass
    
    def enhance_audio(self, audio_data: np.ndarray) -> np.ndarray:
        # Enhancement implementation
        pass
```

### **5. Dependency Inversion Principle (DIP)** {#5-dependency-inversion-principle-dip}

High-level modules don't depend on low-level modules:

```python
# ✅ GOOD: Dependency inversion
class TTSOrchestrator:
    """High-level module depends on abstractions."""
    
    def __init__(self, 
                 tts_engine: BaseTTSEngine,
                 voice_manager: VoiceManager,
                 audio_processor: AudioProcessor):
        self.tts_engine = tts_engine
        self.voice_manager = voice_manager
        self.audio_processor = audio_processor
    
    def generate_speech(self, text: str, voice_params: Dict) -> Dict:
        # Uses abstractions, not concrete implementations
        voice_profile = self.voice_manager.create_voice_profile(voice_params)
        audio_data = self.tts_engine.generate_speech(text, voice_profile)
        enhanced_audio = self.audio_processor.enhance_audio(audio_data)
        return {"audio": enhanced_audio, "success": True}
```

---

## 🏗️ **Component Architecture** {#component-architecture}

### **Presentation Layer** {#presentation-layer}

#### **FastAPI Web Interface** {#fastapi-web-interface}
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

app = FastAPI(title="TTS Storytelling API")

class SpeechRequest(BaseModel):
    text: str
    voice_description: str = "default"
    language: str = "auto"

@app.post("/generate-speech")
async def generate_speech(request: SpeechRequest) -> Dict[str, Any]:
    """Generate speech from text with voice customization."""
    try:
        result = tts_orchestrator.generate_speech(
            text=request.text,
            voice_params={"description": request.voice_description}
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "healthy", "service": "tts-storytelling"}
```

#### **CLI Interface** {#cli-interface}
```python
import click
from rich.console import Console
from rich.table import Table

@click.command()
@click.option('--text', required=True, help='Text to convert to speech')
@click.option('--voice', default='default', help='Voice description')
@click.option('--output', default='output.wav', help='Output file path')
def generate_speech(text: str, voice: str, output: str):
    """Generate speech from text using CLI."""
    console = Console()
    
    with console.status("[bold green]Generating speech..."):
        result = tts_orchestrator.generate_speech(
            text=text,
            voice_params={"description": voice}
        )
    
    if result["success"]:
        console.print(f"✅ Speech generated: {output}")
    else:
        console.print(f"❌ Error: {result.get('error', 'Unknown error')}")
```

---

**Last Updated:** 2025-02-08  
**Architecture Version:** 2.0.0  
**Maintained By:** Technical Architecture Team 