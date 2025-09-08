"""
Voice Style Control System

Implements SF-035: Voice Style Control with narrator, character, professional
styles and context-aware adjustments following Strategy and Factory patterns.

References:
- SF-035: Voice Style Control
- FDD-3.3: Voice Style Specification
- TDD-3.1: Design Patterns for Voice Processing
"""
# pylint: disable=too-many-lines
# Complex voice style control system with comprehensive styles

import logging
import re
from typing import Dict, Any, List, Optional, Union, Tuple
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum

from src.tts_storytelling.utils.common import setup_logger
from src.tts_storytelling.core.voice_validation import (
    VoiceParameterValidationService,
)
from src.tts_storytelling.core.voice_preview import VoicePreviewService
from src.tts_storytelling.core.prosodic_control import (
    ProsodicController,
    ProsodicControlRequest,
)
from src.tts_storytelling.utils.common_patterns import setup_core_logger


class VoiceStyle(Enum):
    """Voice style categories for different speaking contexts."""

    NARRATOR = "narrator"  # Storytelling, audiobook narration
    CHARACTER = "character"  # Character dialogue, role-playing
    PROFESSIONAL = "professional"  # Business, formal presentations
    CONVERSATIONAL = "conversational"  # Casual, everyday speech
    EDUCATIONAL = "educational"  # Teaching, explanatory content
    DRAMATIC = "dramatic"  # Theater, performance
    NEWS = "news"  # News reporting, journalism
    DOCUMENTARY = "documentary"  # Documentary narration


class NarratorStyle(Enum):
    """Specific narrator sub-styles."""

    STORYTELLER = "storyteller"  # Classic storytelling
    AUDIOBOOK = "audiobook"  # Audiobook narration
    DOCUMENTARY_NARRATOR = "documentary_narrator"  # Documentary voice
    OMNISCIENT = "omniscient"  # All-knowing narrator
    INTIMATE = "intimate"  # Personal, close narration
    EPIC = "epic"  # Grand, sweeping narration


class CharacterStyle(Enum):
    """Specific character sub-styles."""

    PROTAGONIST = "protagonist"  # Main character
    ANTAGONIST = "antagonist"  # Villain, opposing character
    SIDEKICK = "sidekick"  # Supporting character
    WISE_MENTOR = "wise_mentor"  # Mentor figure
    CHILD = "child"  # Child character
    ELDERLY = "elderly"  # Elderly character
    AUTHORITY = "authority"  # Authority figure
    MYSTERIOUS = "mysterious"  # Mysterious character


class ProfessionalStyle(Enum):
    """Specific professional sub-styles."""

    EXECUTIVE = "executive"  # Business executive
    PRESENTER = "presenter"  # Conference presenter
    TEACHER = "teacher"  # Educational instructor
    CONSULTANT = "consultant"  # Professional consultant
    SALES = "sales"  # Sales presentation
    TECHNICAL = "technical"  # Technical explanation
    CUSTOMER_SERVICE = "customer_service"  # Customer support
    LEGAL = "legal"  # Legal professional


class StyleContext(Enum):
    """Context categories for style adaptation."""

    FORMAL = "formal"  # Formal settings
    INFORMAL = "informal"  # Casual settings
    INTIMATE = "intimate"  # Personal, close settings
    PUBLIC = "public"  # Public speaking
    BROADCAST = "broadcast"  # Media, broadcasting
    INTERACTIVE = "interactive"  # Interactive content
    MONOLOGUE = "monologue"  # Single speaker
    DIALOGUE = "dialogue"  # Multiple speakers


class StyleIntensity(Enum):
    """Intensity levels for style application."""

    SUBTLE = "subtle"  # Light style application
    MODERATE = "moderate"  # Standard style application
    STRONG = "strong"  # Pronounced style application
    DRAMATIC = "dramatic"  # Exaggerated style application


@dataclass
class StyleCharacteristics:  # pylint: disable=too-many-instance-attributes
    """
    Comprehensive style characteristics.

    Defines voice parameters and adjustments specific to different
    speaking styles and contexts.
    """

    # Core style parameters
    speaking_pace: float = 1.0  # Overall pace adjustment
    articulation_clarity: float = 1.0  # Pronunciation clarity
    emotional_range: float = 1.0  # Emotional expression range
    authority_level: float = 1.0  # Authority/confidence level
    intimacy_level: float = 1.0  # Personal/intimate quality

    # Prosodic adjustments
    pitch_variation: float = 1.0  # Pitch range variation
    volume_dynamics: float = 1.0  # Volume expression range
    rhythm_pattern: float = 1.0  # Speech rhythm style
    pause_strategy: float = 1.0  # Strategic pause usage
    emphasis_style: float = 1.0  # Emphasis patterns

    # Character traits
    warmth: float = 1.0  # Warmth/friendliness
    credibility: float = 1.0  # Trustworthiness
    engagement: float = 1.0  # Audience engagement
    sophistication: float = 1.0  # Sophistication level
    approachability: float = 1.0  # Accessibility

    # Style-specific adjustments
    narrative_flow: float = 1.0  # Story flow quality
    dialogue_naturalness: float = 1.0  # Conversation naturalness
    professional_polish: float = 1.0  # Professional quality
    dramatic_flair: float = 1.0  # Theatrical quality
    educational_clarity: float = 1.0  # Teaching effectiveness

    # Context adaptations
    audience_awareness: float = 1.0  # Audience consideration
    setting_appropriateness: float = 1.0  # Context appropriateness
    medium_optimization: float = 1.0  # Medium-specific optimization
    interaction_readiness: float = 1.0  # Interactive capability

    # Quality metrics
    authenticity: float = 1.0  # Style authenticity
    consistency: float = 1.0  # Style consistency
    effectiveness: float = 1.0  # Style effectiveness
    naturalness: float = 1.0  # Overall naturalness
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert characteristics to dictionary."""
        return {
            "speaking_pace": self.speaking_pace,
            "articulation_clarity": self.articulation_clarity,
            "emotional_range": self.emotional_range,
            "authority_level": self.authority_level,
            "intimacy_level": self.intimacy_level,
            "pitch_variation": self.pitch_variation,
            "volume_dynamics": self.volume_dynamics,
            "rhythm_pattern": self.rhythm_pattern,
            "pause_strategy": self.pause_strategy,
            "emphasis_style": self.emphasis_style,
            "warmth": self.warmth,
            "credibility": self.credibility,
            "engagement": self.engagement,
            "sophistication": self.sophistication,
            "approachability": self.approachability,
            "narrative_flow": self.narrative_flow,
            "dialogue_naturalness": self.dialogue_naturalness,
            "professional_polish": self.professional_polish,
            "dramatic_flair": self.dramatic_flair,
            "educational_clarity": self.educational_clarity,
            "audience_awareness": self.audience_awareness,
            "setting_appropriateness": self.setting_appropriateness,
            "medium_optimization": self.medium_optimization,
            "interaction_readiness": self.interaction_readiness,
            "authenticity": self.authenticity,
            "consistency": self.consistency,
            "effectiveness": self.effectiveness,
            "naturalness": self.naturalness,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StyleCharacteristics":
        """Create characteristics from dictionary."""
        return cls(**data)


@dataclass
class StyleControlRequest:  # pylint: disable=too-many-instance-attributes
    """
    Request for voice style control.

    Encapsulates all parameters needed for comprehensive style
    control with context-aware adjustments.
    """

    # Primary style selection
    primary_style: Optional[VoiceStyle] = None
    style_subtype: Optional[
        Union[NarratorStyle, CharacterStyle, ProfessionalStyle, str]
    ] = None
    style_intensity: StyleIntensity = StyleIntensity.MODERATE

    # Context and setting
    context: Optional[StyleContext] = None
    audience_type: Optional[str] = None  # "children", "adults", "professionals", etc.
    content_type: Optional[str] = None  # "story", "presentation", "dialogue", etc.
    medium: Optional[str] = None  # "audiobook", "podcast", "video", etc.

    # Style customization
    emphasize_traits: List[str] = field(default_factory=list)  # Traits to emphasize
    minimize_traits: List[str] = field(default_factory=list)  # Traits to minimize
    custom_adjustments: Dict[str, float] = field(default_factory=dict)

    # Adaptation preferences
    adapt_to_content: bool = True  # Adapt style to content analysis
    maintain_consistency: bool = True  # Maintain style consistency
    allow_variations: bool = True  # Allow natural variations
    optimize_for_medium: bool = True  # Optimize for delivery medium

    # Advanced options
    blend_styles: List[VoiceStyle] = field(default_factory=list)  # Multiple style blend
    style_progression: Optional[Dict[str, float]] = None  # Style changes over time
    emotional_anchoring: Optional[str] = None  # Emotional baseline
    character_backstory: Optional[str] = None  # Character context for style

    # Quality preferences
    prioritize_authenticity: bool = True
    prioritize_engagement: bool = True
    prioritize_clarity: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StyleControlResult:  # pylint: disable=too-many-instance-attributes
    """
    Result of voice style control.

    Contains transformed voice parameters, style characteristics,
    and quality assessment data.
    """

    request: StyleControlRequest
    success: bool = False
    applied_style: Optional[VoiceStyle] = None
    style_characteristics: Optional[StyleCharacteristics] = None
    transformed_parameters: Optional[Dict[str, Any]] = None

    # Style quality metrics
    authenticity_score: float = 0.0  # 0-1 style authenticity
    consistency_score: float = 0.0  # 0-1 style consistency
    engagement_score: float = 0.0  # 0-1 audience engagement
    appropriateness_score: float = 0.0  # 0-1 context appropriateness
    overall_effectiveness: float = 0.0  # 0-1 overall style effectiveness

    # Analysis and feedback
    style_analysis: Dict[str, Any] = field(default_factory=dict)
    content_adaptation: List[str] = field(default_factory=list)
    context_adjustments: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    # Performance data
    processing_time: float = 0.0
    style_confidence: float = 0.0  # Confidence in style application
    adaptation_level: float = 0.0  # Level of content adaptation applied
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "applied_style": self.applied_style.value if self.applied_style else None,
            "style_characteristics": (
                self.style_characteristics.to_dict()
                if self.style_characteristics
                else None
            ),
            "transformed_parameters": self.transformed_parameters,
            "authenticity_score": self.authenticity_score,
            "consistency_score": self.consistency_score,
            "engagement_score": self.engagement_score,
            "appropriateness_score": self.appropriateness_score,
            "overall_effectiveness": self.overall_effectiveness,
            "style_analysis": self.style_analysis,
            "content_adaptation": self.content_adaptation,
            "context_adjustments": self.context_adjustments,
            "recommendations": self.recommendations,
            "warnings": self.warnings,
            "processing_time": self.processing_time,
            "style_confidence": self.style_confidence,
            "adaptation_level": self.adaptation_level,
            "metadata": self.metadata,
        }


class StyleCharacteristicsProvider(ABC):
    """
    Abstract provider for style characteristics.

    Implements Strategy Pattern for different approaches to generating
    style-specific voice characteristics and adaptations.
    """

    @abstractmethod
    def get_narrator_characteristics(
        self, subtype: Optional[NarratorStyle] = None
    ) -> StyleCharacteristics:
        """Get narrator style characteristics."""
        raise NotImplementedError

    @abstractmethod
    def get_character_characteristics(
        self, subtype: Optional[CharacterStyle] = None
    ) -> StyleCharacteristics:
        """Get character style characteristics."""
        raise NotImplementedError

    @abstractmethod
    def get_professional_characteristics(
        self, subtype: Optional[ProfessionalStyle] = None
    ) -> StyleCharacteristics:
        """Get professional style characteristics."""
        raise NotImplementedError

    @abstractmethod
    def adapt_to_context(
        self,
        characteristics: StyleCharacteristics,
        context: StyleContext,
        intensity: StyleIntensity,
    ) -> StyleCharacteristics:
        """Adapt characteristics to context and intensity."""
        raise NotImplementedError


class ComprehensiveStyleProvider(StyleCharacteristicsProvider):
    """
    Comprehensive style characteristics provider.

    Implements research-based style characteristics with context-aware
    adaptations and audience-specific adjustments.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize comprehensive style provider."""
        self.logger = setup_core_logger(
            __name__, logger, setup_logger, "voice_customizer"
        )

        # Initialize style mappings
        self.narrator_styles = self._initialize_narrator_styles()
        self.character_styles = self._initialize_character_styles()
        self.professional_styles = self._initialize_professional_styles()
        self.context_adjustments = self._initialize_context_adjustments()
        self.intensity_multipliers = self._initialize_intensity_multipliers()

        self.logger.info("Comprehensive Style Provider initialized")

    def get_narrator_characteristics(
        self, subtype: Optional[NarratorStyle] = None
    ) -> StyleCharacteristics:
        """Get narrator style characteristics."""
        base_characteristics = StyleCharacteristics(
            speaking_pace=0.9,  # Slightly slower for clarity
            articulation_clarity=1.2,  # Clear articulation
            emotional_range=1.3,  # Rich emotional expression
            authority_level=1.1,  # Moderate authority
            intimacy_level=1.2,  # Personal connection
            pitch_variation=1.2,  # Engaging variation
            volume_dynamics=1.1,  # Dynamic range
            rhythm_pattern=1.1,  # Narrative rhythm
            pause_strategy=1.3,  # Strategic pauses
            emphasis_style=1.2,  # Story emphasis
            warmth=1.3,  # Warm delivery
            credibility=1.2,  # Trustworthy
            engagement=1.4,  # Highly engaging
            sophistication=1.1,  # Sophisticated
            approachability=1.3,  # Accessible
            narrative_flow=1.5,  # Excellent flow
            authenticity=1.2,
            consistency=1.3,
            effectiveness=1.3,
            naturalness=1.2,
        )

        if subtype:
            subtype_adjustments = self.narrator_styles.get(subtype.value, {})
            base_characteristics = self._apply_adjustments(
                base_characteristics, subtype_adjustments
            )

        return base_characteristics

    def get_character_characteristics(
        self, subtype: Optional[CharacterStyle] = None
    ) -> StyleCharacteristics:
        """Get character style characteristics."""
        base_characteristics = StyleCharacteristics(
            speaking_pace=1.1,  # Natural pace
            articulation_clarity=1.1,  # Clear but natural
            emotional_range=1.5,  # High emotional range
            authority_level=1.0,  # Variable by character
            intimacy_level=1.1,  # Personal delivery
            pitch_variation=1.3,  # Character expression
            volume_dynamics=1.2,  # Expressive volume
            rhythm_pattern=1.0,  # Natural rhythm
            pause_strategy=1.1,  # Character pauses
            emphasis_style=1.3,  # Character emphasis
            warmth=1.2,  # Character warmth
            credibility=1.1,  # Character authenticity
            engagement=1.3,  # Character engagement
            sophistication=1.0,  # Variable sophistication
            approachability=1.2,  # Character accessibility
            dialogue_naturalness=1.5,  # Natural dialogue
            dramatic_flair=1.2,  # Character drama
            authenticity=1.4,  # High authenticity
            consistency=1.2,
            effectiveness=1.3,
            naturalness=1.3,
        )

        if subtype:
            subtype_adjustments = self.character_styles.get(subtype.value, {})
            base_characteristics = self._apply_adjustments(
                base_characteristics, subtype_adjustments
            )

        return base_characteristics

    def get_professional_characteristics(
        self, subtype: Optional[ProfessionalStyle] = None
    ) -> StyleCharacteristics:
        """Get professional style characteristics."""
        base_characteristics = StyleCharacteristics(
            speaking_pace=1.0,  # Professional pace
            articulation_clarity=1.3,  # Very clear
            emotional_range=0.9,  # Controlled emotion
            authority_level=1.3,  # High authority
            intimacy_level=0.8,  # Professional distance
            pitch_variation=1.0,  # Controlled variation
            volume_dynamics=1.0,  # Consistent volume
            rhythm_pattern=1.1,  # Professional rhythm
            pause_strategy=1.2,  # Strategic pauses
            emphasis_style=1.1,  # Professional emphasis
            warmth=0.9,  # Professional warmth
            credibility=1.4,  # High credibility
            engagement=1.1,  # Professional engagement
            sophistication=1.4,  # High sophistication
            approachability=0.9,  # Professional approach
            professional_polish=1.5,  # High polish
            educational_clarity=1.2,  # Clear communication
            authenticity=1.2,
            consistency=1.4,  # High consistency
            effectiveness=1.3,
            naturalness=1.1,
        )

        if subtype:
            subtype_adjustments = self.professional_styles.get(subtype.value, {})
            base_characteristics = self._apply_adjustments(
                base_characteristics, subtype_adjustments
            )

        return base_characteristics

    def adapt_to_context(
        self,
        characteristics: StyleCharacteristics,
        context: StyleContext,
        intensity: StyleIntensity,
    ) -> StyleCharacteristics:
        """Adapt characteristics to context and intensity."""
        # Apply context adjustments
        context_adjustments = self.context_adjustments.get(context.value, {})
        adapted = self._apply_adjustments(characteristics, context_adjustments)

        # Apply intensity multipliers
        intensity_multiplier = self.intensity_multipliers.get(intensity.value, 1.0)
        adapted = self._apply_intensity(adapted, intensity_multiplier)

        return adapted

    def _initialize_narrator_styles(self) -> Dict[str, Dict[str, float]]:
        """Initialize narrator sub-style adjustments."""
        return {
            NarratorStyle.STORYTELLER.value: {
                "warmth": 1.2,
                "engagement": 1.3,
                "dramatic_flair": 1.3,
                "narrative_flow": 1.4,
                "intimacy_level": 1.3,
            },
            NarratorStyle.AUDIOBOOK.value: {
                "articulation_clarity": 1.3,
                "consistency": 1.4,
                "speaking_pace": 0.95,
                "professional_polish": 1.2,
            },
            NarratorStyle.DOCUMENTARY_NARRATOR.value: {
                "authority_level": 1.3,
                "credibility": 1.4,
                "educational_clarity": 1.3,
                "sophistication": 1.3,
            },
            NarratorStyle.OMNISCIENT.value: {
                "authority_level": 1.4,
                "sophistication": 1.4,
                "emotional_range": 1.2,
                "credibility": 1.3,
            },
            NarratorStyle.INTIMATE.value: {
                "intimacy_level": 1.5,
                "warmth": 1.4,
                "speaking_pace": 0.9,
                "volume_dynamics": 0.9,
            },
            NarratorStyle.EPIC.value: {
                "dramatic_flair": 1.5,
                "authority_level": 1.4,
                "emotional_range": 1.4,
                "pitch_variation": 1.3,
            },
        }

    def _initialize_character_styles(self) -> Dict[str, Dict[str, float]]:
        """Initialize character sub-style adjustments."""
        return {
            CharacterStyle.PROTAGONIST.value: {
                "engagement": 1.4,
                "credibility": 1.3,
                "warmth": 1.2,
                "authority_level": 1.2,
            },
            CharacterStyle.ANTAGONIST.value: {
                "authority_level": 1.3,
                "dramatic_flair": 1.4,
                "sophistication": 1.2,
                "warmth": 0.7,
            },
            CharacterStyle.SIDEKICK.value: {
                "approachability": 1.4,
                "warmth": 1.3,
                "engagement": 1.3,
                "speaking_pace": 1.1,
            },
            CharacterStyle.WISE_MENTOR.value: {
                "authority_level": 1.3,
                "credibility": 1.4,
                "sophistication": 1.3,
                "speaking_pace": 0.9,
            },
            CharacterStyle.CHILD.value: {
                "pitch_variation": 1.4,
                "emotional_range": 1.4,
                "speaking_pace": 1.2,
                "approachability": 1.5,
            },
            CharacterStyle.ELDERLY.value: {
                "authority_level": 1.2,
                "sophistication": 1.3,
                "speaking_pace": 0.9,
                "warmth": 1.2,
            },
            CharacterStyle.AUTHORITY.value: {
                "authority_level": 1.5,
                "credibility": 1.4,
                "professional_polish": 1.3,
                "articulation_clarity": 1.2,
            },
            CharacterStyle.MYSTERIOUS.value: {
                "intimacy_level": 0.8,
                "dramatic_flair": 1.3,
                "pause_strategy": 1.3,
                "sophistication": 1.2,
            },
        }

    def _initialize_professional_styles(self) -> Dict[str, Dict[str, float]]:
        """Initialize professional sub-style adjustments."""
        return {
            ProfessionalStyle.EXECUTIVE.value: {
                "authority_level": 1.5,
                "credibility": 1.4,
                "sophistication": 1.4,
                "professional_polish": 1.4,
            },
            ProfessionalStyle.PRESENTER.value: {
                "engagement": 1.3,
                "articulation_clarity": 1.3,
                "audience_awareness": 1.4,
                "volume_dynamics": 1.2,
            },
            ProfessionalStyle.TEACHER.value: {
                "educational_clarity": 1.5,
                "engagement": 1.3,
                "warmth": 1.1,
                "speaking_pace": 0.95,
            },
            ProfessionalStyle.CONSULTANT.value: {
                "credibility": 1.4,
                "sophistication": 1.3,
                "professional_polish": 1.3,
                "articulation_clarity": 1.2,
            },
            ProfessionalStyle.SALES.value: {
                "engagement": 1.4,
                "warmth": 1.2,
                "enthusiasm": 1.3,
                "approachability": 1.2,
            },
            ProfessionalStyle.TECHNICAL.value: {
                "articulation_clarity": 1.4,
                "educational_clarity": 1.4,
                "precision": 1.3,
                "speaking_pace": 0.95,
            },
            ProfessionalStyle.CUSTOMER_SERVICE.value: {
                "warmth": 1.3,
                "approachability": 1.4,
                "engagement": 1.2,
                "professional_polish": 1.2,
            },
            ProfessionalStyle.LEGAL.value: {
                "authority_level": 1.4,
                "articulation_clarity": 1.4,
                "credibility": 1.5,
                "sophistication": 1.4,
            },
        }

    def _initialize_context_adjustments(self) -> Dict[str, Dict[str, float]]:
        """Initialize context-specific adjustments."""
        return {
            StyleContext.FORMAL.value: {
                "professional_polish": 1.3,
                "sophistication": 1.2,
                "articulation_clarity": 1.2,
                "warmth": 0.9,
            },
            StyleContext.INFORMAL.value: {
                "approachability": 1.2,
                "warmth": 1.2,
                "dialogue_naturalness": 1.2,
                "professional_polish": 0.9,
            },
            StyleContext.INTIMATE.value: {
                "intimacy_level": 1.4,
                "warmth": 1.3,
                "volume_dynamics": 0.9,
                "speaking_pace": 0.9,
            },
            StyleContext.PUBLIC.value: {
                "volume_dynamics": 1.2,
                "articulation_clarity": 1.3,
                "audience_awareness": 1.3,
                "authority_level": 1.1,
            },
            StyleContext.BROADCAST.value: {
                "professional_polish": 1.3,
                "articulation_clarity": 1.3,
                "consistency": 1.3,
                "medium_optimization": 1.3,
            },
            StyleContext.INTERACTIVE.value: {
                "engagement": 1.3,
                "approachability": 1.2,
                "interaction_readiness": 1.4,
                "dialogue_naturalness": 1.2,
            },
            StyleContext.MONOLOGUE.value: {
                "narrative_flow": 1.2,
                "consistency": 1.2,
                "engagement": 1.1,
                "authority_level": 1.1,
            },
            StyleContext.DIALOGUE.value: {
                "dialogue_naturalness": 1.4,
                "interaction_readiness": 1.3,
                "engagement": 1.2,
                "emotional_range": 1.2,
            },
        }

    def _initialize_intensity_multipliers(self) -> Dict[str, float]:
        """Initialize style intensity multipliers."""
        return {
            StyleIntensity.SUBTLE.value: 0.7,
            StyleIntensity.MODERATE.value: 1.0,
            StyleIntensity.STRONG.value: 1.3,
            StyleIntensity.DRAMATIC.value: 1.6,
        }

    def _apply_adjustments(
        self, characteristics: StyleCharacteristics, adjustments: Dict[str, float]
    ) -> StyleCharacteristics:
        """Apply style adjustments to characteristics."""
        # Create a copy to avoid modifying original
        char_dict = characteristics.to_dict()

        for parameter, multiplier in adjustments.items():
            if parameter in char_dict and isinstance(
                char_dict[parameter], (int, float)
            ):
                char_dict[parameter] = char_dict[parameter] * multiplier

        return StyleCharacteristics.from_dict(char_dict)

    def _apply_intensity(
        self, characteristics: StyleCharacteristics, intensity_multiplier: float
    ) -> StyleCharacteristics:
        """Apply intensity multiplier to style characteristics."""
        char_dict = characteristics.to_dict()

        # Parameters that scale with intensity
        intensity_parameters = [
            "emotional_range",
            "pitch_variation",
            "volume_dynamics",
            "dramatic_flair",
            "engagement",
            "pause_strategy",
            "emphasis_style",
            "narrative_flow",
        ]

        for parameter in intensity_parameters:
            if parameter in char_dict:
                # Apply intensity scaling: deviation from 1.0 is multiplied
                base_value = char_dict[parameter]
                deviation = (base_value - 1.0) * intensity_multiplier
                char_dict[parameter] = 1.0 + deviation

        return StyleCharacteristics.from_dict(char_dict)


class ContentAnalyzer:
    """
    Content analyzer for style adaptation.

    Analyzes text content to provide context-aware style recommendations
    and adaptations.
    """

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize content analyzer."""
        self.logger = setup_core_logger(
            __name__, logger, setup_logger, "voice_customizer"
        )

        # Content pattern definitions
        self.narrative_patterns = self._initialize_narrative_patterns()
        self.dialogue_patterns = self._initialize_dialogue_patterns()
        self.professional_patterns = self._initialize_professional_patterns()
        self.emotional_indicators = self._initialize_emotional_indicators()

    def analyze_content(self, text: str) -> Dict[str, Any]:
        """Analyze content for style recommendations."""
        if not text or not text.strip():
            return {"content_type": "unknown", "confidence": 0.0}

        analysis = {
            "text_length": len(text),
            "word_count": len(text.split()),
            "sentence_count": len([s for s in text.split(".") if s.strip()]),
            "content_type": self._determine_content_type(text),
            "narrative_elements": self._analyze_narrative_elements(text),
            "dialogue_presence": self._analyze_dialogue_presence(text),
            "emotional_tone": self._analyze_emotional_tone(text),
            "formality_level": self._analyze_formality_level(text),
            "complexity_level": self._analyze_complexity_level(text),
            "audience_indicators": self._analyze_audience_indicators(text),
            "style_recommendations": [],
        }

        # Generate style recommendations based on analysis
        analysis["style_recommendations"] = self._generate_style_recommendations(
            analysis
        )

        return analysis

    def _determine_content_type(self, text: str) -> str:
        """Determine the primary content type."""
        text_lower = text.lower()

        # Check for narrative indicators
        narrative_score = sum(
            1 for pattern in self.narrative_patterns if pattern in text_lower
        )

        # Check for dialogue indicators
        dialogue_score = sum(
            1 for pattern in self.dialogue_patterns if pattern in text_lower
        )

        # Check for professional indicators
        professional_score = sum(
            1 for pattern in self.professional_patterns if pattern in text_lower
        )

        # Determine dominant type
        scores = {
            "narrative": narrative_score,
            "dialogue": dialogue_score,
            "professional": professional_score,
        }

        return max(scores, key=scores.get) if max(scores.values()) > 0 else "general"

    def _analyze_narrative_elements(self, text: str) -> Dict[str, Any]:
        """Analyze narrative elements in text."""
        # Look for storytelling indicators
        story_indicators = [
            "once upon a time",
            "long ago",
            "in a land",
            "there was",
            "the story",
            "chapter",
            "narrator",
            "tale",
            "legend",
        ]

        present_indicators = [
            indicator for indicator in story_indicators if indicator in text.lower()
        ]

        return {
            "has_narrative_structure": len(present_indicators) > 0,
            "story_indicators": present_indicators,
            "narrative_strength": min(len(present_indicators) / 3.0, 1.0),
        }

    def _analyze_dialogue_presence(self, text: str) -> Dict[str, Any]:
        """Analyze dialogue presence in text."""
        # Count dialogue markers
        quote_count = text.count('"') + text.count("'")
        dialogue_tags = len(
            re.findall(r"(said|asked|replied|answered|exclaimed)", text, re.IGNORECASE)
        )

        return {
            "has_dialogue": quote_count > 2 or dialogue_tags > 0,
            "quote_count": quote_count,
            "dialogue_tags": dialogue_tags,
            "dialogue_density": (quote_count + dialogue_tags)
            / max(len(text.split()), 1),
        }

    def _analyze_emotional_tone(self, text: str) -> Dict[str, Any]:
        """Analyze emotional tone of text."""
        text_lower = text.lower()
        emotional_scores = {}

        for emotion, indicators in self.emotional_indicators.items():
            score = sum(1 for indicator in indicators if indicator in text_lower)
            emotional_scores[emotion] = score

        # Determine dominant emotion
        dominant_emotion = (
            max(emotional_scores, key=emotional_scores.get)
            if emotional_scores
            else "neutral"
        )
        emotional_intensity = max(emotional_scores.values()) / max(
            len(text.split()) / 10, 1
        )

        return {
            "dominant_emotion": dominant_emotion,
            "emotional_intensity": min(emotional_intensity, 1.0),
            "emotion_scores": emotional_scores,
        }

    def _analyze_formality_level(self, text: str) -> float:
        """Analyze formality level of text."""
        formal_indicators = [
            "furthermore",
            "consequently",
            "therefore",
            "however",
            "respectively",
            "specifically",
            "accordingly",
            "nevertheless",
        ]

        informal_indicators = [
            "gonna",
            "wanna",
            "hey",
            "yeah",
            "cool",
            "awesome",
            "stuff",
            "things",
            "kinda",
            "sorta",
        ]

        formal_count = sum(
            1 for indicator in formal_indicators if indicator in text.lower()
        )
        informal_count = sum(
            1 for indicator in informal_indicators if indicator in text.lower()
        )

        if formal_count + informal_count == 0:
            return 0.5  # Neutral

        formality = formal_count / (formal_count + informal_count)
        return formality

    def _analyze_complexity_level(self, text: str) -> float:
        """Analyze text complexity level."""
        words = text.split()
        if not words:
            return 0.0

        # Simple complexity metrics
        avg_word_length = sum(len(word) for word in words) / len(words)
        long_words = sum(1 for word in words if len(word) > 6)
        complexity_ratio = long_words / len(words)

        # Normalize to 0-1 scale
        complexity = (avg_word_length / 10.0 + complexity_ratio) / 2.0
        return min(complexity, 1.0)

    def _analyze_audience_indicators(self, text: str) -> Dict[str, float]:
        """Analyze audience indicators in text."""
        audience_patterns = {
            "children": [
                "kids",
                "children",
                "little",
                "fun",
                "play",
                "magic",
                "adventure",
            ],
            "adults": [
                "professional",
                "analysis",
                "research",
                "development",
                "strategy",
            ],
            "professionals": [
                "business",
                "corporate",
                "executive",
                "management",
                "leadership",
            ],
            "educators": ["students", "learning", "education", "teach", "curriculum"],
        }

        audience_scores = {}
        text_lower = text.lower()

        for audience, patterns in audience_patterns.items():
            score = sum(1 for pattern in patterns if pattern in text_lower)
            audience_scores[audience] = score / max(len(text.split()) / 20, 1)

        return audience_scores

    def _generate_style_recommendations(
        self, analysis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate style recommendations based on content analysis."""
        recommendations = []

        content_type = analysis["content_type"]

        # Content type based recommendations
        if content_type == "narrative":
            if analysis["narrative_elements"]["narrative_strength"] > 0.3:
                recommendations.append(
                    {
                        "style": VoiceStyle.NARRATOR,
                        "subtype": NarratorStyle.STORYTELLER,
                        "confidence": analysis["narrative_elements"][
                            "narrative_strength"
                        ],
                        "reason": "Strong narrative structure detected",
                    }
                )

        elif content_type == "dialogue":
            if analysis["dialogue_presence"]["dialogue_density"] > 0.1:
                recommendations.append(
                    {
                        "style": VoiceStyle.CHARACTER,
                        "subtype": None,
                        "confidence": min(
                            analysis["dialogue_presence"]["dialogue_density"] * 5, 1.0
                        ),
                        "reason": "Dialogue-heavy content",
                    }
                )

        elif content_type == "professional":
            recommendations.append(
                {
                    "style": VoiceStyle.PROFESSIONAL,
                    "subtype": ProfessionalStyle.PRESENTER,
                    "confidence": 0.8,
                    "reason": "Professional content indicators",
                }
            )

        # Emotional tone recommendations
        emotional_tone = analysis["emotional_tone"]
        if emotional_tone["emotional_intensity"] > 0.3:
            if emotional_tone["dominant_emotion"] in ["excitement", "joy"]:
                recommendations.append(
                    {
                        "style": VoiceStyle.CHARACTER,
                        "intensity": StyleIntensity.STRONG,
                        "confidence": emotional_tone["emotional_intensity"],
                        "reason": f"High {emotional_tone['dominant_emotion']} detected",
                    }
                )

        # Formality recommendations
        formality = analysis["formality_level"]
        if formality > 0.7:
            recommendations.append(
                {
                    "context": StyleContext.FORMAL,
                    "confidence": formality,
                    "reason": "High formality level",
                }
            )
        elif formality < 0.3:
            recommendations.append(
                {
                    "context": StyleContext.INFORMAL,
                    "confidence": 1.0 - formality,
                    "reason": "Informal language detected",
                }
            )

        return recommendations

    def _initialize_narrative_patterns(self) -> List[str]:
        """Initialize narrative pattern indicators."""
        return [
            "story",
            "tale",
            "legend",
            "myth",
            "chapter",
            "narrator",
            "once upon",
            "long ago",
            "in the beginning",
            "the end",
            "protagonist",
            "hero",
            "villain",
            "adventure",
            "journey",
            "quest",
            "kingdom",
            "forest",
            "castle",
            "dragon",
        ]

    def _initialize_dialogue_patterns(self) -> List[str]:
        """Initialize dialogue pattern indicators."""
        return [
            "said",
            "asked",
            "replied",
            "answered",
            "exclaimed",
            "whispered",
            "shouted",
            "murmured",
            "declared",
            "conversation",
            "chat",
            "talk",
            "speak",
            "voice",
        ]

    def _initialize_professional_patterns(self) -> List[str]:
        """Initialize professional pattern indicators."""
        return [
            "business",
            "corporate",
            "professional",
            "executive",
            "management",
            "strategy",
            "analysis",
            "research",
            "development",
            "presentation",
            "meeting",
            "conference",
            "report",
            "proposal",
            "project",
            "team",
            "client",
        ]

    def _initialize_emotional_indicators(self) -> Dict[str, List[str]]:
        """Initialize emotional indicator patterns."""
        return {
            "excitement": [
                "exciting",
                "amazing",
                "fantastic",
                "incredible",
                "wonderful",
            ],
            "joy": ["happy", "joy", "delighted", "cheerful", "pleasant", "smile"],
            "sadness": ["sad", "sorrow", "grief", "melancholy", "tears", "cry"],
            "anger": ["angry", "furious", "rage", "mad", "irritated", "frustrated"],
            "fear": [
                "scared",
                "afraid",
                "terrified",
                "frightened",
                "worried",
                "anxious",
            ],
            "surprise": ["surprised", "shocked", "amazed", "astonished", "stunned"],
            "calm": ["peaceful", "serene", "tranquil", "calm", "relaxed", "gentle"],
        }


class VoiceStyleController:
    """
    Main controller for voice style control.

    Implements Facade Pattern providing unified interface for style
    control with context-aware adaptations and content analysis.
    """

    def __init__(
        self,
        style_provider: Optional[StyleCharacteristicsProvider] = None,
        content_analyzer: Optional[ContentAnalyzer] = None,
        prosodic_controller: Optional[ProsodicController] = None,
        validation_service: Optional[VoiceParameterValidationService] = None,
        preview_service: Optional[VoicePreviewService] = None,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize voice style controller."""
        self.style_provider = style_provider or ComprehensiveStyleProvider()
        self.content_analyzer = content_analyzer or ContentAnalyzer()
        self.prosodic_controller = prosodic_controller
        self.validation_service = validation_service
        self.preview_service = preview_service

        self.logger = setup_core_logger(
            __name__, logger, setup_logger, "voice_customizer"
        )

        # Style application cache
        self._style_cache: Dict[str, StyleCharacteristics] = {}

        self.logger.info("Voice Style Controller initialized")

    def apply_style(
        self,
        base_parameters: Dict[str, Any],
        request: StyleControlRequest,
        content_text: Optional[str] = None,
        validate_result: bool = True,
    ) -> StyleControlResult:
        """
        Apply voice style control to parameters.

        Args:
            base_parameters: Original voice parameters
            request: Style control request
            content_text: Text content for adaptation
            validate_result: Whether to validate result parameters

        Returns:
            StyleControlResult: Style control result with metrics
        """
        import time  # pylint: disable=import-outside-toplevel

        start_time = time.time()
        result = StyleControlResult(request=request)

        try:
            # Analyze content if provided
            content_analysis = None
            if content_text and request.adapt_to_content:
                content_analysis = self.content_analyzer.analyze_content(content_text)
                result.content_adaptation = self._extract_content_adaptations(
                    content_analysis
                )

            # Get style characteristics
            style_characteristics = self._get_style_characteristics(
                request, content_analysis
            )

            # Apply context and intensity adjustments
            if request.context:
                style_characteristics = self.style_provider.adapt_to_context(
                    style_characteristics, request.context, request.style_intensity
                )
                result.context_adjustments.append(
                    f"Applied {request.context.value} context"
                )

            # Apply custom adjustments
            if request.custom_adjustments:
                style_characteristics = self._apply_custom_adjustments(
                    style_characteristics, request.custom_adjustments
                )

            # Transform voice parameters
            transformed_params = self._transform_voice_parameters(
                base_parameters, style_characteristics, request
            )

            # Apply prosodic control if available
            if (
                self.prosodic_controller
                and request.style_intensity != StyleIntensity.SUBTLE
            ):
                prosodic_request = self._create_prosodic_request(style_characteristics)
                prosodic_result = self.prosodic_controller.control_prosody(
                    transformed_params, prosodic_request, validate_result=False
                )
                if prosodic_result.success:
                    transformed_params = prosodic_result.transformed_parameters
                    result.context_adjustments.append("Applied prosodic style control")

            # Validate result if requested
            if validate_result and self.validation_service:
                validation = self.validation_service.validate_parameters(
                    transformed_params, auto_correct=True
                )
                if validation.corrected_parameters:
                    transformed_params.update(validation.corrected_parameters)
                    result.warnings.append(
                        f"Applied {len(validation.corrected_parameters)} parameter corrections"
                    )

            # Calculate quality metrics
            result.authenticity_score = self._calculate_authenticity_score(
                style_characteristics, request
            )
            result.consistency_score = style_characteristics.consistency
            result.engagement_score = style_characteristics.engagement
            result.appropriateness_score = self._calculate_appropriateness_score(
                style_characteristics, request, content_analysis
            )
            result.overall_effectiveness = (
                result.authenticity_score
                + result.consistency_score
                + result.engagement_score
                + result.appropriateness_score
            ) / 4.0

            # Generate style analysis
            result.style_analysis = self._generate_style_analysis(
                style_characteristics, request, content_analysis
            )

            # Generate recommendations
            result.recommendations = self._generate_style_recommendations(
                request, style_characteristics, result, content_analysis
            )

            # Set successful result
            result.success = True
            result.applied_style = request.primary_style
            result.style_characteristics = style_characteristics
            result.transformed_parameters = transformed_params
            result.processing_time = time.time() - start_time
            result.style_confidence = self._calculate_style_confidence(
                style_characteristics, request
            )
            result.adaptation_level = len(result.content_adaptation) / max(
                len(request.emphasize_traits), 1
            )

            self.logger.info(
                "Style control completed: %s style applied with %.2f effectiveness",
                request.primary_style.value if request.primary_style else "custom",
                result.overall_effectiveness,
            )

        except Exception as e:  # pylint: disable=broad-exception-caught
            # Broad exception needed for various style control issues
            result.success = False
            result.warnings.append(f"Style control failed: {str(e)}")
            result.processing_time = time.time() - start_time
            self.logger.error("Style control failed: %s", e)

        return result

    def get_style_presets(self) -> Dict[str, StyleCharacteristics]:
        """Get predefined style characteristic presets."""
        presets = {}

        # Narrator presets
        for narrator_style in NarratorStyle:
            characteristics = self.style_provider.get_narrator_characteristics(
                narrator_style
            )
            presets[f"narrator_{narrator_style.value}"] = characteristics

        # Character presets
        for character_style in CharacterStyle:
            characteristics = self.style_provider.get_character_characteristics(
                character_style
            )
            presets[f"character_{character_style.value}"] = characteristics

        # Professional presets
        for professional_style in ProfessionalStyle:
            characteristics = self.style_provider.get_professional_characteristics(
                professional_style
            )
            presets[f"professional_{professional_style.value}"] = characteristics

        self.logger.debug("Generated %d style presets", len(presets))
        return presets

    def compare_styles(
        self,
        base_parameters: Dict[str, Any],
        style_requests: List[StyleControlRequest],
        content_text: Optional[str] = None,
    ) -> Dict[str, StyleControlResult]:
        """Compare multiple style applications."""
        results = {}

        for i, request in enumerate(style_requests):
            result = self.apply_style(
                base_parameters, request, content_text, validate_result=False
            )
            style_name = (
                request.primary_style.value
                if request.primary_style
                else f"custom_{i+1}"
            )
            results[style_name] = result

        self.logger.info("Compared %d style applications", len(style_requests))
        return results

    async def preview_style(
        self,
        base_parameters: Dict[str, Any],
        request: StyleControlRequest,
        preview_text: Optional[str] = None,
        content_text: Optional[str] = None,
    ):
        """Generate preview of styled voice."""
        if not self.preview_service:
            raise ValueError("Preview service not available")

        # Apply style control
        style_result = self.apply_style(base_parameters, request, content_text)

        if not style_result.success:
            raise ValueError(f"Style control failed: {style_result.warnings}")

        # Use content text for preview if no specific preview text
        if not preview_text and content_text:
            # Use first few sentences of content
            sentences = content_text.split(".")[:2]
            preview_text = ". ".join(sentences).strip()
            if preview_text and not preview_text.endswith("."):
                preview_text += "."

        # Generate preview with styled parameters
        preview_result = await self.preview_service.generate_preview(
            text=preview_text,
            voice_parameters=style_result.transformed_parameters,
            validate_parameters=False,  # Already validated
            auto_text=preview_text is None,
        )

        # Add style control metadata
        preview_result.metadata.update(
            {
                "style_control": style_result.to_dict(),
                "applied_style": request.primary_style.value
                if request.primary_style
                else "custom",
                "style_intensity": request.style_intensity.value,
                "context": request.context.value if request.context else None,
            }
        )

        self.logger.info("Generated style control preview")
        return preview_result

    def analyze_content_for_style(self, content_text: str) -> Dict[str, Any]:
        """Analyze content and provide style recommendations."""
        if not content_text or not content_text.strip():
            return {"error": "Empty content provided"}

        analysis = self.content_analyzer.analyze_content(content_text)

        # Add style mapping recommendations
        style_mappings = {
            "narrative": VoiceStyle.NARRATOR,
            "dialogue": VoiceStyle.CHARACTER,
            "professional": VoiceStyle.PROFESSIONAL,
        }

        content_type = analysis.get("content_type", "general")
        if content_type in style_mappings:
            analysis["recommended_primary_style"] = style_mappings[content_type]

        # Add context recommendations
        formality = analysis.get("formality_level", 0.5)
        if formality > 0.7:
            analysis["recommended_context"] = StyleContext.FORMAL
        elif formality < 0.3:
            analysis["recommended_context"] = StyleContext.INFORMAL
        else:
            analysis["recommended_context"] = StyleContext.PUBLIC

        self.logger.debug("Analyzed content for style recommendations")
        return analysis

    def _get_style_characteristics(
        self,
        request: StyleControlRequest,
        content_analysis: Optional[Dict[str, Any]] = None,
    ) -> StyleCharacteristics:
        """Get style characteristics for request."""
        # Create cache key
        cache_key = self._create_style_cache_key(request)

        # Check cache
        if cache_key in self._style_cache:
            return self._style_cache[cache_key]

        # Get base characteristics
        if request.primary_style == VoiceStyle.NARRATOR:
            subtype = (
                request.style_subtype
                if isinstance(request.style_subtype, NarratorStyle)
                else None
            )
            characteristics = self.style_provider.get_narrator_characteristics(subtype)
        elif request.primary_style == VoiceStyle.CHARACTER:
            subtype = (
                request.style_subtype
                if isinstance(request.style_subtype, CharacterStyle)
                else None
            )
            characteristics = self.style_provider.get_character_characteristics(subtype)
        elif request.primary_style == VoiceStyle.PROFESSIONAL:
            subtype = (
                request.style_subtype
                if isinstance(request.style_subtype, ProfessionalStyle)
                else None
            )
            characteristics = self.style_provider.get_professional_characteristics(
                subtype
            )
        else:
            # Default characteristics for other styles
            characteristics = StyleCharacteristics()

        # Apply content-based adaptations
        if content_analysis and request.adapt_to_content:
            characteristics = self._apply_content_adaptations(
                characteristics, content_analysis
            )

        # Apply trait emphasis/minimization
        if request.emphasize_traits or request.minimize_traits:
            characteristics = self._apply_trait_adjustments(
                characteristics, request.emphasize_traits, request.minimize_traits
            )

        # Cache result
        self._style_cache[cache_key] = characteristics

        return characteristics

    def _transform_voice_parameters(
        self,
        base_parameters: Dict[str, Any],
        characteristics: StyleCharacteristics,
        request: StyleControlRequest,
    ) -> Dict[str, Any]:
        """Transform voice parameters based on style characteristics."""
        transformed = base_parameters.copy()

        # Apply style characteristics to voice parameters
        parameter_mappings = {
            "speed": characteristics.speaking_pace,
            "pitch": 1.0 + (characteristics.pitch_variation - 1.0) * 0.3,
            "volume": 1.0 + (characteristics.volume_dynamics - 1.0) * 0.2,
            "clarity": characteristics.articulation_clarity,
            "warmth": characteristics.warmth,
            "authority": characteristics.authority_level,
            "engagement": characteristics.engagement,
            "sophistication": characteristics.sophistication,
        }

        for param, multiplier in parameter_mappings.items():
            if param in transformed:
                transformed[param] = float(transformed[param] * multiplier)
            else:
                transformed[param] = multiplier

        # Add style metadata
        transformed["applied_style"] = (
            request.primary_style.value if request.primary_style else "custom"
        )
        transformed["style_intensity"] = request.style_intensity.value
        transformed["style_context"] = (
            request.context.value if request.context else None
        )

        # Add style characteristics
        transformed["style_authenticity"] = characteristics.authenticity
        transformed["style_consistency"] = characteristics.consistency
        transformed["style_effectiveness"] = characteristics.effectiveness

        return transformed

    def _apply_custom_adjustments(
        self,
        characteristics: StyleCharacteristics,
        adjustments: Dict[str, float],
    ) -> StyleCharacteristics:
        """Apply custom adjustments to characteristics."""
        char_dict = characteristics.to_dict()

        for parameter, value in adjustments.items():
            if parameter in char_dict:
                char_dict[parameter] = value

        return StyleCharacteristics.from_dict(char_dict)

    def _apply_content_adaptations(
        self,
        characteristics: StyleCharacteristics,
        content_analysis: Dict[str, Any],
    ) -> StyleCharacteristics:
        """Apply content-based adaptations to characteristics."""
        char_dict = characteristics.to_dict()

        # Adjust based on emotional tone
        emotional_tone = content_analysis.get("emotional_tone", {})
        if emotional_tone.get("emotional_intensity", 0) > 0.5:
            char_dict["emotional_range"] *= 1.2
            char_dict["engagement"] *= 1.1

        # Adjust based on complexity
        complexity = content_analysis.get("complexity_level", 0.5)
        if complexity > 0.7:
            char_dict["articulation_clarity"] *= 1.1
            char_dict["speaking_pace"] *= 0.95
        elif complexity < 0.3:
            char_dict["speaking_pace"] *= 1.05
            char_dict["approachability"] *= 1.1

        # Adjust based on formality
        formality = content_analysis.get("formality_level", 0.5)
        if formality > 0.7:
            char_dict["professional_polish"] *= 1.2
            char_dict["sophistication"] *= 1.1
        elif formality < 0.3:
            char_dict["warmth"] *= 1.1
            char_dict["approachability"] *= 1.1

        return StyleCharacteristics.from_dict(char_dict)

    def _apply_trait_adjustments(
        self,
        characteristics: StyleCharacteristics,
        emphasize_traits: List[str],
        minimize_traits: List[str],
    ) -> StyleCharacteristics:
        """Apply trait emphasis and minimization."""
        char_dict = characteristics.to_dict()

        # Emphasize specified traits
        for trait in emphasize_traits:
            if trait in char_dict:
                char_dict[trait] = min(char_dict[trait] * 1.3, 2.0)

        # Minimize specified traits
        for trait in minimize_traits:
            if trait in char_dict:
                char_dict[trait] = max(char_dict[trait] * 0.7, 0.3)

        return StyleCharacteristics.from_dict(char_dict)

    def _create_prosodic_request(self, characteristics: StyleCharacteristics):
        """Create prosodic control request from style characteristics."""
        if not ProsodicControlRequest:
            return None

        # Map style characteristics to prosodic controls
        speed_multiplier = characteristics.speaking_pace
        pitch_multiplier = 1.0 + (characteristics.pitch_variation - 1.0) * 0.5
        volume_multiplier = 1.0 + (characteristics.volume_dynamics - 1.0) * 0.3

        return ProsodicControlRequest(
            speed_control=speed_multiplier,
            pitch_control=pitch_multiplier,
            volume_control=volume_multiplier,
            enhance_expressiveness=characteristics.emotional_range > 1.2,
            preserve_naturalness=characteristics.naturalness > 1.0,
            optimize_intelligibility=characteristics.articulation_clarity > 1.1,
        )

    def _calculate_authenticity_score(
        self, characteristics: StyleCharacteristics, request: StyleControlRequest
    ) -> float:
        """Calculate style authenticity score."""
        # Base authenticity from characteristics
        base_score = characteristics.authenticity

        # Adjust for style-specific factors
        if request.primary_style == VoiceStyle.NARRATOR:
            # Narrator authenticity factors
            narrator_factors = [
                characteristics.narrative_flow,
                characteristics.engagement,
                characteristics.warmth,
            ]
            base_score *= sum(narrator_factors) / len(narrator_factors)

        elif request.primary_style == VoiceStyle.CHARACTER:
            # Character authenticity factors
            character_factors = [
                characteristics.dialogue_naturalness,
                characteristics.emotional_range,
                characteristics.authenticity,
            ]
            base_score *= sum(character_factors) / len(character_factors)

        elif request.primary_style == VoiceStyle.PROFESSIONAL:
            # Professional authenticity factors
            professional_factors = [
                characteristics.professional_polish,
                characteristics.credibility,
                characteristics.articulation_clarity,
            ]
            base_score *= sum(professional_factors) / len(professional_factors)

        return max(0.0, min(1.0, base_score))

    def _calculate_appropriateness_score(
        self,
        characteristics: StyleCharacteristics,
        request: StyleControlRequest,
        content_analysis: Optional[Dict[str, Any]],
    ) -> float:
        """Calculate context appropriateness score."""
        base_score = characteristics.setting_appropriateness

        # Adjust for context match
        if request.context and content_analysis:
            formality = content_analysis.get("formality_level", 0.5)

            if request.context == StyleContext.FORMAL and formality > 0.6:
                base_score *= 1.2
            elif request.context == StyleContext.INFORMAL and formality < 0.4:
                base_score *= 1.2
            elif request.context == StyleContext.PUBLIC:
                base_score *= 1.1  # Generally appropriate

        # Adjust for audience match
        if request.audience_type and content_analysis:
            audience_scores = content_analysis.get("audience_indicators", {})
            if request.audience_type in audience_scores:
                base_score *= 1.0 + audience_scores[request.audience_type]

        return max(0.0, min(1.0, base_score))

    def _calculate_style_confidence(
        self, characteristics: StyleCharacteristics, request: StyleControlRequest
    ) -> float:
        """Calculate confidence in style application."""
        confidence_factors = [
            characteristics.authenticity,
            characteristics.consistency,
            characteristics.effectiveness,
        ]

        # Adjust for request specificity
        if request.primary_style and request.style_subtype:
            confidence_factors.append(1.0)  # High specificity
        elif request.primary_style:
            confidence_factors.append(0.8)  # Medium specificity
        else:
            confidence_factors.append(0.6)  # Low specificity

        return sum(confidence_factors) / len(confidence_factors)

    def _create_style_cache_key(self, request: StyleControlRequest) -> str:
        """Create cache key for style request."""
        key_components = [
            str(request.primary_style),
            str(request.style_subtype),
            str(request.style_intensity),
            str(request.context),
            str(sorted(request.emphasize_traits)),
            str(sorted(request.minimize_traits)),
        ]
        return "_".join(key_components)

    def _extract_content_adaptations(
        self, content_analysis: Dict[str, Any]
    ) -> List[str]:
        """Extract content adaptations from analysis."""
        adaptations = []

        content_type = content_analysis.get("content_type")
        if content_type != "general":
            adaptations.append(f"Adapted for {content_type} content")

        emotional_tone = content_analysis.get("emotional_tone", {})
        if emotional_tone.get("emotional_intensity", 0) > 0.3:
            emotion = emotional_tone.get("dominant_emotion", "neutral")
            adaptations.append(f"Enhanced for {emotion} emotional tone")

        formality = content_analysis.get("formality_level", 0.5)
        if formality > 0.7:
            adaptations.append("Increased formality for professional tone")
        elif formality < 0.3:
            adaptations.append("Increased warmth for informal tone")

        return adaptations

    def _generate_style_analysis(
        self,
        characteristics: StyleCharacteristics,
        request: StyleControlRequest,
        content_analysis: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate comprehensive style analysis."""
        analysis = {
            "applied_style": request.primary_style.value
            if request.primary_style
            else "custom",
            "style_subtype": (
                request.style_subtype.value
                if hasattr(request.style_subtype, "value")
                else str(request.style_subtype)
            ),
            "intensity_level": request.style_intensity.value,
            "key_characteristics": self._identify_key_characteristics(characteristics),
            "style_strengths": self._identify_style_strengths(characteristics),
            "adaptation_summary": self._summarize_adaptations(
                request, content_analysis
            ),
        }

        return analysis

    def _identify_key_characteristics(
        self, characteristics: StyleCharacteristics
    ) -> List[str]:
        """Identify key characteristics of the applied style."""
        char_dict = characteristics.to_dict()
        key_chars = []

        # Find characteristics significantly above baseline
        for param, value in char_dict.items():
            if isinstance(value, (int, float)) and value > 1.2:
                key_chars.append(f"Enhanced {param.replace('_', ' ')}")

        return key_chars[:5]  # Top 5 characteristics

    def _identify_style_strengths(
        self, characteristics: StyleCharacteristics
    ) -> List[str]:
        """Identify strengths of the applied style."""
        strengths = []

        if characteristics.engagement > 1.2:
            strengths.append("High audience engagement")
        if characteristics.authenticity > 1.2:
            strengths.append("Authentic style delivery")
        if characteristics.credibility > 1.2:
            strengths.append("Strong credibility and trust")
        if characteristics.warmth > 1.2:
            strengths.append("Warm and approachable tone")
        if characteristics.professional_polish > 1.2:
            strengths.append("Professional polish and refinement")

        return strengths

    def _summarize_adaptations(
        self,
        request: StyleControlRequest,
        content_analysis: Optional[Dict[str, Any]],
    ) -> Dict[str, str]:
        """Summarize adaptations made."""
        summary = {}

        if request.context:
            summary["context"] = f"Optimized for {request.context.value} setting"

        if request.audience_type:
            summary["audience"] = f"Tailored for {request.audience_type} audience"

        if content_analysis and request.adapt_to_content:
            content_type = content_analysis.get("content_type", "general")
            summary["content"] = f"Adapted for {content_type} content type"

        if request.emphasize_traits:
            summary["emphasis"] = f"Emphasized: {', '.join(request.emphasize_traits)}"

        return summary

    def _generate_style_recommendations(
        self,
        request: StyleControlRequest,
        characteristics: StyleCharacteristics,
        result: StyleControlResult,
        content_analysis: Optional[Dict[str, Any]],
    ) -> List[str]:
        """Generate style improvement recommendations."""
        recommendations = []

        # Authenticity recommendations
        if result.authenticity_score < 0.7:
            if request.primary_style == VoiceStyle.NARRATOR:
                recommendations.append(
                    "Consider enhancing narrative flow for better storytelling authenticity"
                )
            elif request.primary_style == VoiceStyle.CHARACTER:
                recommendations.append(
                    "Increase emotional range for more authentic character portrayal"
                )
            elif request.primary_style == VoiceStyle.PROFESSIONAL:
                recommendations.append(
                    "Enhance professional polish for better business authenticity"
                )

        # Context recommendations
        if result.appropriateness_score < 0.7:
            if request.context == StyleContext.FORMAL:
                recommendations.append(
                    "Increase sophistication and reduce warmth for formal contexts"
                )
            elif request.context == StyleContext.INFORMAL:
                recommendations.append(
                    "Enhance warmth and approachability for informal settings"
                )

        # Content-specific recommendations
        if content_analysis:
            complexity = content_analysis.get("complexity_level", 0.5)
            if complexity > 0.7 and characteristics.articulation_clarity < 1.2:
                recommendations.append(
                    "Enhance articulation clarity for complex content"
                )

            emotional_intensity = content_analysis.get("emotional_tone", {}).get(
                "emotional_intensity", 0
            )
            if emotional_intensity > 0.5 and characteristics.emotional_range < 1.3:
                recommendations.append(
                    "Increase emotional range to match content intensity"
                )

        # Intensity recommendations
        if (
            request.style_intensity == StyleIntensity.SUBTLE
            and result.engagement_score < 0.6
        ):
            recommendations.append(
                "Consider increasing style intensity for better engagement"
            )

        # General effectiveness recommendations
        if result.overall_effectiveness < 0.7:
            recommendations.append(
                "Review style selection - consider alternative styles for this content"
            )

        return recommendations


def create_voice_style_controller(
    prosodic_controller: Optional[ProsodicController] = None,
    validation_service: Optional[VoiceParameterValidationService] = None,
    preview_service: Optional[VoicePreviewService] = None,
) -> VoiceStyleController:
    """
    Factory function to create voice style controller with dependencies.

    Args:
        prosodic_controller: Prosodic control service (optional)
        validation_service: Parameter validation service (optional)
        preview_service: Voice preview service (optional)

    Returns:
        VoiceStyleController: Configured voice style controller
    """
    # Create style provider and content analyzer
    style_provider = ComprehensiveStyleProvider()
    content_analyzer = ContentAnalyzer()

    return VoiceStyleController(
        style_provider=style_provider,
        content_analyzer=content_analyzer,
        prosodic_controller=prosodic_controller,
        validation_service=validation_service,
        preview_service=preview_service,
    )
