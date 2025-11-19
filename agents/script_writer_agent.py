"""
ScriptWriterAgent: Creates compelling video scripts for webinar promotions
"""
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ScriptWriterAgent:
    """
    Agent responsible for creating compelling, platform-optimized video scripts
    from webinar details.
    """

    def __init__(self):
        self.name = "ScriptWriterAgent"
        self.platform_configs = {
            "instagram": {"duration": 30, "aspect_ratio": "1:1", "style": "dynamic"},
            "instagram_story": {"duration": 15, "aspect_ratio": "9:16", "style": "energetic"},
            "linkedin": {"duration": 45, "aspect_ratio": "16:9", "style": "professional"},
            "twitter": {"duration": 30, "aspect_ratio": "16:9", "style": "dynamic"},
            "youtube": {"duration": 60, "aspect_ratio": "16:9", "style": "professional"},
            "facebook": {"duration": 30, "aspect_ratio": "1:1", "style": "dynamic"}
        }

    async def execute(self, webinar_data: Dict[str, Any], preferences: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Create a video script from webinar data.

        Args:
            webinar_data: Structured webinar information from WebScraperAgent
            preferences: User preferences for video style, duration, platform

        Returns:
            Structured script with scenes, narration, and visual descriptions
        """
        logger.info(f"Creating script for webinar: {webinar_data['webinar']['title']}")

        # Get platform configuration
        platform = preferences.get('target_platform', 'instagram') if preferences else 'instagram'
        config = self.platform_configs.get(platform, self.platform_configs['instagram'])

        # Override with user preferences if provided
        if preferences:
            config.update({
                k: v for k, v in preferences.items()
                if k in ['duration_seconds', 'aspect_ratio', 'style'] and v is not None
            })

        # Generate script structure
        script = self._create_script_structure(webinar_data, config)

        # Create scenes based on duration
        script['scenes'] = self._generate_scenes(webinar_data, script)

        # Add call-to-action
        script['call_to_action'] = self._create_cta(webinar_data, script)

        # Validate script quality
        self._validate_script(script)

        logger.info(f"Script created with {len(script['scenes'])} scenes for {platform}")
        return script

    def _create_script_structure(self, webinar_data: Dict, config: Dict) -> Dict[str, Any]:
        """Create the base script structure."""
        duration = config.get('duration_seconds', config.get('duration', 30))

        return {
            "video_config": {
                "total_duration_seconds": duration,
                "target_platform": config.get('platform', 'instagram'),
                "aspect_ratio": config.get('aspect_ratio', '1:1'),
                "style": config.get('style', 'professional')
            },
            "scenes": [],
            "call_to_action": {},
            "music_style": self._determine_music_style(webinar_data, config),
            "pacing": self._determine_pacing(duration)
        }

    def _generate_scenes(self, webinar_data: Dict, script: Dict) -> List[Dict]:
        """Generate scenes based on webinar data and duration."""
        duration = script['video_config']['total_duration_seconds']
        scenes = []

        # Scene distribution based on duration
        if duration <= 15:
            # Short video: Hook + Value + CTA
            scenes.extend([
                self._create_hook_scene(webinar_data, 0, 3),
                self._create_value_scene(webinar_data, 3, 9),
                self._create_cta_scene(webinar_data, 9, 6)
            ])
        elif duration <= 30:
            # Standard video: Hook + Problem + Solution + Value + CTA
            scenes.extend([
                self._create_hook_scene(webinar_data, 0, 3),
                self._create_problem_scene(webinar_data, 3, 5),
                self._create_speaker_scene(webinar_data, 8, 7),
                self._create_value_scene(webinar_data, 15, 10),
                self._create_cta_scene(webinar_data, 25, 5)
            ])
        else:
            # Long video: Full structure
            scenes.extend([
                self._create_hook_scene(webinar_data, 0, 3),
                self._create_problem_scene(webinar_data, 3, 7),
                self._create_speaker_scene(webinar_data, 10, 10),
                self._create_topics_scene(webinar_data, 20, 15),
                self._create_value_scene(webinar_data, 35, 15),
                self._create_urgency_scene(webinar_data, 50, 5),
                self._create_cta_scene(webinar_data, 55, duration - 55)
            ])

        return scenes

    def _create_hook_scene(self, data: Dict, start_time: int, duration: int) -> Dict:
        """Create attention-grabbing opening scene."""
        title = data['webinar']['title']
        target_audience = data['webinar'].get('target_audience', 'professionals')

        # Generate compelling hook based on webinar topic
        hooks = [
            f"Are you ready to transform your {self._extract_topic_area(title)}?",
            f"What if you could {self._extract_benefit(data)}?",
            f"The secret to {self._extract_outcome(title)} revealed!",
            f"Stop struggling with {self._extract_pain_point(data)}!"
        ]

        return {
            "id": 1,
            "start_time": start_time,
            "duration": duration,
            "narration": {
                "text": hooks[0],  # In production, use AI to select best hook
                "voice_style": "energetic",
                "emphasis_words": self._extract_emphasis_words(hooks[0])
            },
            "visuals": {
                "description": "Dynamic opening with animated text reveal and gradient background",
                "type": "title_card",
                "text_overlay": self._shorten_for_overlay(hooks[0]),
                "animation_style": "zoom"
            }
        }

    def _create_problem_scene(self, data: Dict, start_time: int, duration: int) -> Dict:
        """Create scene highlighting the problem or opportunity."""
        topics = data['webinar'].get('topics', [])
        problem_text = self._generate_problem_statement(data)

        return {
            "id": 2,
            "start_time": start_time,
            "duration": duration,
            "narration": {
                "text": problem_text,
                "voice_style": "professional",
                "emphasis_words": []
            },
            "visuals": {
                "description": "Split screen showing problem visualization with concerned professionals",
                "type": "action_shot",
                "text_overlay": "The Challenge",
                "animation_style": "slide_up"
            }
        }

    def _create_speaker_scene(self, data: Dict, start_time: int, duration: int) -> Dict:
        """Create scene introducing the speaker(s)."""
        speakers = data.get('speakers', [])
        if not speakers:
            return self._create_value_scene(data, start_time, duration)

        speaker = speakers[0]  # Focus on primary speaker
        intro_text = f"Join {speaker.get('name', 'industry expert')} {speaker.get('title', '')} as they reveal proven strategies for success."

        return {
            "id": 3,
            "start_time": start_time,
            "duration": duration,
            "narration": {
                "text": intro_text,
                "voice_style": "professional",
                "emphasis_words": [speaker.get('name', '')]
            },
            "visuals": {
                "description": "Speaker headshot with professional background, credentials appear",
                "type": "speaker_intro",
                "text_overlay": f"{speaker.get('name', '')}\n{speaker.get('title', '')}",
                "show_speaker_image": True,
                "animation_style": "fade_in"
            }
        }

    def _create_topics_scene(self, data: Dict, start_time: int, duration: int) -> Dict:
        """Create scene listing key topics."""
        topics = data['webinar'].get('topics', [])
        takeaways = data['webinar'].get('key_takeaways', [])

        items = topics[:3] if topics else takeaways[:3]

        narration_text = "You'll discover: " + ", ".join(items) if items else "Practical strategies for immediate results"

        return {
            "id": 4,
            "start_time": start_time,
            "duration": duration,
            "narration": {
                "text": narration_text,
                "voice_style": "energetic",
                "emphasis_words": []
            },
            "visuals": {
                "description": "Animated list of key topics appearing one by one",
                "type": "info_graphic",
                "text_overlay": "\n".join([f"• {item}" for item in items[:3]]),
                "animation_style": "slide_up"
            }
        }

    def _create_value_scene(self, data: Dict, start_time: int, duration: int) -> Dict:
        """Create scene emphasizing value and benefits."""
        takeaways = data['webinar'].get('key_takeaways', [])
        value_text = self._generate_value_proposition(data)

        return {
            "id": 5,
            "start_time": start_time,
            "duration": duration,
            "narration": {
                "text": value_text,
                "voice_style": "professional",
                "emphasis_words": ["transform", "results", "success"]
            },
            "visuals": {
                "description": "Dynamic montage of success imagery with upward trending graphs",
                "type": "action_shot",
                "text_overlay": "Transform Your Results",
                "animation_style": "zoom"
            }
        }

    def _create_urgency_scene(self, data: Dict, start_time: int, duration: int) -> Dict:
        """Create scene with urgency element."""
        event_date = data['event'].get('date', 'soon')
        urgency_text = f"Limited seats available for this exclusive webinar on {event_date}!"

        return {
            "id": 6,
            "start_time": start_time,
            "duration": duration,
            "narration": {
                "text": urgency_text,
                "voice_style": "energetic",
                "emphasis_words": ["Limited", "exclusive"]
            },
            "visuals": {
                "description": "Countdown timer animation with calendar showing event date",
                "type": "info_graphic",
                "text_overlay": "Limited Seats!",
                "animation_style": "bounce"
            }
        }

    def _create_cta_scene(self, data: Dict, start_time: int, duration: int) -> Dict:
        """Create call-to-action scene."""
        registration_url = data['event'].get('registration_url', 'Register Now')

        return {
            "id": 7,
            "start_time": start_time,
            "duration": duration,
            "narration": {
                "text": "Register now and secure your spot!",
                "voice_style": "energetic",
                "emphasis_words": ["Register", "now"]
            },
            "visuals": {
                "description": "Bold CTA button with website URL and registration animation",
                "type": "cta",
                "text_overlay": "Register Now",
                "animation_style": "pulse"
            }
        }

    def _create_cta(self, data: Dict, script: Dict) -> Dict:
        """Create the call-to-action structure."""
        duration = script['video_config']['total_duration_seconds']

        return {
            "text": "Register Now",
            "url": data['event'].get('registration_url', ''),
            "start_time": duration - 3,
            "duration": 3,
            "style": "button"
        }

    def _determine_music_style(self, data: Dict, config: Dict) -> str:
        """Determine appropriate music style based on content."""
        style = config.get('style', 'professional')

        music_mapping = {
            "professional": "corporate",
            "dynamic": "upbeat",
            "energetic": "energetic",
            "minimal": "minimal"
        }

        return music_mapping.get(style, "corporate")

    def _determine_pacing(self, duration: int) -> str:
        """Determine video pacing based on duration."""
        if duration <= 15:
            return "fast"
        elif duration <= 30:
            return "medium"
        else:
            return "medium"

    def _extract_topic_area(self, title: str) -> str:
        """Extract the main topic area from title."""
        # Simplified extraction - in production use NLP
        keywords = ["marketing", "sales", "leadership", "technology", "strategy", "growth"]
        title_lower = title.lower()

        for keyword in keywords:
            if keyword in title_lower:
                return keyword

        return "business"

    def _extract_benefit(self, data: Dict) -> str:
        """Extract main benefit from webinar data."""
        takeaways = data['webinar'].get('key_takeaways', [])
        if takeaways:
            return takeaways[0].lower()
        return "achieve breakthrough results"

    def _extract_outcome(self, title: str) -> str:
        """Extract desired outcome from title."""
        # Simplified - in production use AI
        return "success in your field"

    def _extract_pain_point(self, data: Dict) -> str:
        """Extract pain point from webinar data."""
        # Analyze topics and description to find pain points
        return "common challenges"

    def _extract_emphasis_words(self, text: str) -> List[str]:
        """Extract words that should be emphasized."""
        emphasis_keywords = ["transform", "ready", "secret", "revealed", "exclusive", "limited"]
        words = []

        for word in emphasis_keywords:
            if word.lower() in text.lower():
                words.append(word)

        return words[:2]  # Limit to 2 emphasis words

    def _shorten_for_overlay(self, text: str) -> str:
        """Shorten text for visual overlay."""
        if len(text) > 30:
            # Take first meaningful part
            parts = text.split()
            short = ""
            for part in parts:
                if len(short + part) < 25:
                    short += part + " "
                else:
                    break
            return short.strip() + "..."
        return text

    def _generate_problem_statement(self, data: Dict) -> str:
        """Generate problem statement from webinar data."""
        target = data['webinar'].get('target_audience', 'professionals')
        topics = data['webinar'].get('topics', [])

        if topics:
            return f"Many {target} struggle with {topics[0].lower()}, missing out on growth opportunities."
        return f"Most {target} face challenges that hold them back from reaching their full potential."

    def _generate_value_proposition(self, data: Dict) -> str:
        """Generate value proposition from webinar data."""
        takeaways = data['webinar'].get('key_takeaways', [])

        if takeaways:
            return f"Walk away with {len(takeaways)} actionable strategies you can implement immediately for measurable results."
        return "Get proven strategies and practical insights you can apply right away."

    def _validate_script(self, script: Dict) -> None:
        """Validate script quality and structure."""
        if not script['scenes']:
            raise ValueError("Script has no scenes")

        total_duration = sum(scene['duration'] for scene in script['scenes'])
        expected_duration = script['video_config']['total_duration_seconds']

        if abs(total_duration - expected_duration) > 2:
            logger.warning(f"Scene duration mismatch: {total_duration}s vs {expected_duration}s expected")

        # Check for hook in first scene
        first_scene = script['scenes'][0]
        if first_scene['duration'] > 3:
            logger.warning("Hook scene is longer than 3 seconds")

        # Check for CTA
        if not script['call_to_action']:
            raise ValueError("Script missing call-to-action")

    def get_prompt(self) -> str:
        """Return the agent prompt for Claude Agent SDK."""
        return """
        You are the ScriptWriterAgent, expert in creating compelling video scripts for social media webinar promotions.

        OBJECTIVE: Create scripts that:
        1. Hook viewers in first 3 seconds
        2. Communicate value proposition clearly
        3. Highlight speaker credibility
        4. List key takeaways
        5. End with strong CTA

        SCRIPT STRUCTURE:
        - Scene 1 (0-3s): HOOK - Attention-grabbing question/statement
        - Scene 2 (3-8s): PROBLEM/OPPORTUNITY - Pain point addressed
        - Scene 3 (8-15s): SOLUTION - Speaker intro + topics preview
        - Scene 4 (15-25s): VALUE - Key takeaways with visuals
        - Scene 5 (25-30s): CTA - Strong call-to-action with urgency

        PLATFORM OPTIMIZATION:
        - Instagram: Fast-paced, visual-first, captions required
        - LinkedIn: Professional tone, credibility focus
        - Twitter: Concise, data-driven, quick value prop
        - YouTube: Longer acceptable, storytelling approach

        QUALITY CHECKS:
        ✓ Hook is compelling (would YOU stop scrolling?)
        ✓ Value proposition is clear
        ✓ Total duration matches target
        ✓ Each scene has clear visual direction
        ✓ CTA is specific and actionable
        """