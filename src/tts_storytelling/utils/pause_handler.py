"""
Pause Handler for TTS Audio Generation

Handles custom pause markers in text and converts them to audio pauses.

Supported pause markers:
- <pause:0.5s> or <pause:500ms> - Explicit duration
- || - Short pause (0.5s)
- ||| - Medium pause (1.0s)
- |||| - Long pause (2.0s)
"""

import re
from typing import List, Tuple, Dict
import logging


class PauseHandler:
    """Handle pause markers in TTS text."""
    
    # Default pause durations (in seconds)
    DEFAULT_PAUSES = {
        '||': 0.5,      # Short pause
        '|||': 1.0,     # Medium pause
        '||||': 2.0,    # Long pause
    }
    
    # Regex patterns for pause markers
    EXPLICIT_PAUSE_PATTERN = r'<pause:(\d+(?:\.\d+)?)(s|ms)>'
    SIMPLE_PAUSE_PATTERN = r'(\|{2,4})'
    
    def __init__(self):
        """Initialize pause handler."""
        self.logger = logging.getLogger(__name__)
        
    def parse_text_with_pauses(self, text: str) -> List[Dict[str, any]]:
        """
        Parse text and extract segments with pause information.
        
        Args:
            text: Input text with pause markers
            
        Returns:
            List of segments with text and pause info:
            [
                {'type': 'text', 'content': 'Hello world'},
                {'type': 'pause', 'duration': 0.5},
                {'type': 'text', 'content': 'Next sentence'}
            ]
        """
        segments = []
        remaining_text = text
        
        while remaining_text:
            # Check for pause markers at the start
            explicit_match = re.match(self.EXPLICIT_PAUSE_PATTERN, remaining_text)
            simple_match = re.match(self.SIMPLE_PAUSE_PATTERN, remaining_text)
            
            if explicit_match:
                # Handle <pause:1s> or <pause:500ms>
                duration_value = float(explicit_match.group(1))
                unit = explicit_match.group(2)
                
                # Convert to seconds
                if unit == 'ms':
                    duration = duration_value / 1000.0
                else:
                    duration = duration_value
                
                segments.append({
                    'type': 'pause',
                    'duration': duration,
                    'marker': explicit_match.group(0)
                })
                
                remaining_text = remaining_text[explicit_match.end():]
                
            elif simple_match:
                # Handle || or ||| or ||||
                marker = simple_match.group(1)
                duration = self.DEFAULT_PAUSES.get(marker, 0.5)
                
                segments.append({
                    'type': 'pause',
                    'duration': duration,
                    'marker': marker
                })
                
                remaining_text = remaining_text[simple_match.end():]
                
            else:
                # Find next pause marker
                next_explicit = re.search(self.EXPLICIT_PAUSE_PATTERN, remaining_text)
                next_simple = re.search(self.SIMPLE_PAUSE_PATTERN, remaining_text)
                
                # Determine which marker comes first
                next_pos = len(remaining_text)
                if next_explicit and next_simple:
                    next_pos = min(next_explicit.start(), next_simple.start())
                elif next_explicit:
                    next_pos = next_explicit.start()
                elif next_simple:
                    next_pos = next_simple.start()
                
                # Extract text up to next marker (or end)
                text_segment = remaining_text[:next_pos].strip()
                
                if text_segment:
                    segments.append({
                        'type': 'text',
                        'content': text_segment
                    })
                
                remaining_text = remaining_text[next_pos:]
        
        self.logger.info(f"🎵 Parsed text into {len(segments)} segments "
                        f"({sum(1 for s in segments if s['type'] == 'pause')} pauses)")
        
        return segments
    
    def remove_pause_markers(self, text: str) -> str:
        """
        Remove all pause markers from text.
        
        Args:
            text: Text with pause markers
            
        Returns:
            Clean text without pause markers
        """
        # Remove explicit pause markers
        text = re.sub(self.EXPLICIT_PAUSE_PATTERN, ' ', text)
        
        # Remove simple pause markers
        text = re.sub(self.SIMPLE_PAUSE_PATTERN, ' ', text)
        
        # Clean up multiple spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def get_total_pause_duration(self, text: str) -> float:
        """
        Calculate total pause duration in text.
        
        Args:
            text: Text with pause markers
            
        Returns:
            Total pause duration in seconds
        """
        segments = self.parse_text_with_pauses(text)
        return sum(s['duration'] for s in segments if s['type'] == 'pause')
    
    def validate_pause_marker(self, marker: str) -> Tuple[bool, str]:
        """
        Validate if a pause marker is correctly formatted.
        
        Args:
            marker: Pause marker string
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check explicit pause format
        if marker.startswith('<pause:'):
            match = re.fullmatch(self.EXPLICIT_PAUSE_PATTERN, marker)
            if not match:
                return False, "Invalid explicit pause format. Use <pause:1s> or <pause:500ms>"
            
            duration = float(match.group(1))
            unit = match.group(2)
            
            # Validate duration range (0.1s to 10s)
            max_duration = 10000 if unit == 'ms' else 10
            min_duration = 100 if unit == 'ms' else 0.1
            
            if duration < min_duration or duration > max_duration:
                return False, f"Pause duration must be between {min_duration}{unit} and {max_duration}{unit}"
            
            return True, ""
        
        # Check simple pause format
        if re.fullmatch(self.SIMPLE_PAUSE_PATTERN, marker):
            return True, ""
        
        return False, "Invalid pause marker. Use ||, |||, |||| or <pause:1s>"




