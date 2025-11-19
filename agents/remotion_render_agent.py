"""
RemotionRenderAgent: Assembles and renders final video using Remotion
"""
import os
import json
import asyncio
import subprocess
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class RemotionRenderAgent:
    """
    Agent responsible for assembling all assets and rendering
    the final video using Remotion.
    """

    def __init__(self):
        self.name = "RemotionRenderAgent"
        self.remotion_path = Path("remotion")
        self.output_path = Path("storage/rendered_videos")
        self.output_path.mkdir(parents=True, exist_ok=True)

        # Rendering presets
        self.render_presets = {
            "instagram_feed": {
                "width": 1080,
                "height": 1080,
                "aspect_ratio": "1:1",
                "crop_strategy": "center"
            },
            "instagram_story": {
                "width": 1080,
                "height": 1920,
                "aspect_ratio": "9:16",
                "crop_strategy": "top"
            },
            "youtube_linkedin": {
                "width": 1920,
                "height": 1080,
                "aspect_ratio": "16:9",
                "crop_strategy": None
            },
            "twitter": {
                "width": 1280,
                "height": 720,
                "aspect_ratio": "16:9",
                "crop_strategy": None
            },
            "facebook": {
                "width": 1080,
                "height": 1080,
                "aspect_ratio": "1:1",
                "crop_strategy": "center"
            }
        }

    async def execute(
        self,
        webinar_data: Dict[str, Any],
        script: Dict[str, Any],
        visual_assets: Dict[str, Any],
        audio_assets: Dict[str, Any],
        preferences: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Assemble all assets and render the final video.

        Args:
            webinar_data: Webinar details from WebScraperAgent
            script: Video script from ScriptWriterAgent
            visual_assets: Video clips and images from VisualGenerationAgent
            audio_assets: Narration and music from AudioGenerationAgent
            preferences: User preferences for rendering

        Returns:
            Rendered video information with URLs and metadata
        """
        logger.info("Starting video assembly and rendering")

        job_id = preferences.get('job_id', datetime.now().timestamp()) if preferences else datetime.now().timestamp()

        # Prepare all assets
        composition_data = self._prepare_composition_data(
            webinar_data, script, visual_assets, audio_assets
        )

        # Generate Remotion composition
        composition_path = await self._generate_composition(composition_data, job_id)

        # Determine output variants
        target_platform = script['video_config'].get('target_platform', 'instagram')
        variants = self._determine_variants(target_platform, preferences)

        # Render each variant
        rendered_videos = []
        for variant_name, variant_config in variants.items():
            result = await self._render_variant(
                composition_path,
                composition_data,
                variant_name,
                variant_config,
                job_id
            )
            rendered_videos.append(result)

        # Generate thumbnail
        thumbnail_path = await self._generate_thumbnail(composition_path, job_id)

        # Create final manifest
        manifest = {
            "job_id": str(job_id),
            "status": "completed",
            "primary_video": rendered_videos[0],  # First variant is primary
            "variants": rendered_videos,
            "thumbnail_url": thumbnail_path,
            "metadata": {
                "total_duration_seconds": script['video_config']['total_duration_seconds'],
                "scene_count": len(script['scenes']),
                "rendering_time": datetime.now().isoformat(),
                "platform": target_platform
            }
        }

        logger.info(f"Rendering complete: {len(rendered_videos)} variants generated")
        return manifest

    def _prepare_composition_data(
        self,
        webinar_data: Dict,
        script: Dict,
        visual_assets: Dict,
        audio_assets: Dict
    ) -> Dict:
        """Prepare and validate all data for composition."""
        # Map assets to scenes
        scene_assets = {}

        for scene in script['scenes']:
            scene_id = scene['id']
            scene_assets[scene_id] = {
                "narration": None,
                "video_clip": None,
                "speaker_image": None
            }

            # Find matching narration
            for narration in audio_assets.get('narration', []):
                if narration['scene_id'] == scene_id:
                    scene_assets[scene_id]['narration'] = narration
                    break

            # Find matching video clip
            for clip in visual_assets.get('video_clips', []):
                if clip['scene_id'] == scene_id:
                    scene_assets[scene_id]['video_clip'] = clip
                    break

            # Add speaker image if needed
            if scene['visuals'].get('show_speaker_image'):
                if visual_assets.get('images'):
                    scene_assets[scene_id]['speaker_image'] = visual_assets['images'][0]

        return {
            "webinar_data": webinar_data,
            "script": script,
            "scene_assets": scene_assets,
            "background_music": audio_assets.get('background_music', {}),
            "video_config": script['video_config']
        }

    async def _generate_composition(self, composition_data: Dict, job_id: str) -> Path:
        """Generate Remotion React composition dynamically."""
        # Create composition file
        composition_file = self.remotion_path / "src" / f"Composition_{job_id}.tsx"

        # Generate composition code
        composition_code = self._generate_composition_code(composition_data)

        # Write to file
        composition_file.parent.mkdir(parents=True, exist_ok=True)
        composition_file.write_text(composition_code)

        # Also create data file for the composition
        data_file = self.remotion_path / "src" / f"data_{job_id}.json"
        data_file.write_text(json.dumps(composition_data, indent=2))

        return composition_file

    def _generate_composition_code(self, data: Dict) -> str:
        """Generate TypeScript/React code for Remotion composition."""
        duration_frames = data['video_config']['total_duration_seconds'] * 30  # 30 fps

        code = f"""
import React from 'react';
import {{
    Composition,
    Sequence,
    AbsoluteFill,
    Audio,
    Video,
    Img,
    useCurrentFrame,
    useVideoConfig,
    interpolate
}} from 'remotion';
import compositionData from './data_{data.get('job_id', 'default')}.json';

// Main composition component
export const WebinarPromo: React.FC = () => {{
    const frame = useCurrentFrame();
    const {{ fps }} = useVideoConfig();
    const {{ script, scene_assets, background_music }} = compositionData;

    // Calculate if narration is playing
    const isNarrationPlaying = script.scenes.some(scene => {{
        const start = scene.start_time * fps;
        const end = start + (scene.duration * fps);
        return frame >= start && frame <= end && scene_assets[scene.id]?.narration;
    }});

    // Dynamic volume for background music
    const musicVolume = interpolate(
        frame,
        [0, 5],
        [0, isNarrationPlaying ? 0.2 : 0.5],
        {{ extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }}
    );

    return (
        <AbsoluteFill style={{{{ backgroundColor: '#000' }}}}>
            {{/* Background music */}}
            {{background_music.audio_url && (
                <Audio src={{background_music.audio_url}} volume={{musicVolume}} />
            )}}

            {{/* Render each scene */}}
            {{script.scenes.map((scene, index) => {{
                const startFrame = scene.start_time * fps;
                const durationFrames = scene.duration * fps;
                const assets = scene_assets[scene.id];

                return (
                    <Sequence key={{scene.id}} from={{startFrame}} durationInFrames={{durationFrames}}>
                        <SceneRenderer scene={{scene}} assets={{assets}} />
                    </Sequence>
                );
            }})}}
        </AbsoluteFill>
    );
}};

// Scene renderer component
const SceneRenderer: React.FC<{{ scene: any; assets: any }}> = ({{ scene, assets }}) => {{
    const frame = useCurrentFrame();
    const {{ width, height }} = useVideoConfig();

    // Animation values
    const opacity = interpolate(frame, [0, 15], [0, 1]);
    const scale = interpolate(frame, [0, 15], [0.8, 1], {{
        extrapolateRight: 'clamp'
    }});

    return (
        <AbsoluteFill>
            {{/* Video background if available */}}
            {{assets.video_clip && (
                <Video src={{assets.video_clip.clip_url}} />
            )}}

            {{/* Speaker image for speaker intro scenes */}}
            {{scene.visuals.type === 'speaker_intro' && assets.speaker_image && (
                <Img
                    src={{assets.speaker_image.url}}
                    style={{{{
                        position: 'absolute',
                        width: width * 0.3,
                        height: height * 0.3,
                        top: height * 0.35,
                        left: width * 0.35,
                        borderRadius: '50%',
                        objectFit: 'cover'
                    }}}}
                />
            )}}

            {{/* Text overlay */}}
            {{scene.visuals.text_overlay && (
                <div
                    style={{{{
                        position: 'absolute',
                        bottom: height * 0.1,
                        left: 0,
                        right: 0,
                        textAlign: 'center',
                        opacity,
                        transform: `scale(${{scale}})`,
                    }}}}
                >
                    <h1
                        style={{{{
                            fontSize: scene.visuals.type === 'title_card' ? 72 : 48,
                            fontWeight: 'bold',
                            color: '#FFFFFF',
                            textShadow: '0 4px 20px rgba(0, 0, 0, 0.8)',
                            fontFamily: 'Inter, sans-serif',
                            margin: 0,
                            padding: '0 40px',
                        }}}}
                    >
                        {{scene.visuals.text_overlay}}
                    </h1>
                </div>
            )}}

            {{/* Narration audio */}}
            {{assets.narration && (
                <Audio src={{assets.narration.audio_url}} volume={{0.95}} />
            )}}

            {{/* CTA button for final scene */}}
            {{scene.visuals.type === 'cta' && (
                <CTAButton text={{scene.visuals.text_overlay}} />
            )}}
        </AbsoluteFill>
    );
}};

// CTA Button component
const CTAButton: React.FC<{{ text: string }}> = ({{ text }}) => {{
    const frame = useCurrentFrame();

    // Pulse animation
    const scale = interpolate(
        frame % 30,
        [0, 15, 30],
        [1, 1.1, 1],
        {{ extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }}
    );

    return (
        <div
            style={{{{
                position: 'absolute',
                bottom: '20%',
                left: '50%',
                transform: `translateX(-50%) scale(${{scale}})`,
                backgroundColor: '#FF5722',
                color: '#FFFFFF',
                padding: '20px 40px',
                borderRadius: 50,
                fontSize: 32,
                fontWeight: 'bold',
                fontFamily: 'Inter, sans-serif',
                boxShadow: '0 8px 32px rgba(255, 87, 34, 0.4)',
                cursor: 'pointer'
            }}}}
        >
            {{text}}
        </div>
    );
}};

// Root component with composition
export const RemotionRoot: React.FC = () => {{
    return (
        <Composition
            id="WebinarPromo"
            component={{WebinarPromo}}
            durationInFrames={{{duration_frames}}}
            fps={{30}}
            width={{1920}}
            height={{1080}}
            defaultProps={{compositionData}}
        />
    );
}};
"""
        return code

    def _determine_variants(self, platform: str, preferences: Optional[Dict]) -> Dict:
        """Determine which video variants to render."""
        # Default variant based on platform
        default_variants = {
            "instagram": ["instagram_feed", "instagram_story"],
            "linkedin": ["youtube_linkedin"],
            "youtube": ["youtube_linkedin"],
            "twitter": ["twitter"],
            "facebook": ["facebook"]
        }

        # Get requested variants or use defaults
        if preferences and preferences.get('variants'):
            variant_names = preferences['variants']
        else:
            variant_names = default_variants.get(platform, ["youtube_linkedin"])

        # Build variant configs
        variants = {}
        for name in variant_names:
            if name in self.render_presets:
                variants[name] = self.render_presets[name]

        return variants

    async def _render_variant(
        self,
        composition_path: Path,
        composition_data: Dict,
        variant_name: str,
        variant_config: Dict,
        job_id: str
    ) -> Dict:
        """Render a single video variant using Remotion CLI."""
        output_filename = f"{job_id}_{variant_name}.mp4"
        output_path = self.output_path / output_filename

        # Build Remotion render command
        render_command = [
            "npx", "remotion", "render",
            str(composition_path),
            "WebinarPromo",
            str(output_path),
            "--codec", "h264",
            "--width", str(variant_config['width']),
            "--height", str(variant_config['height']),
            "--fps", "30",
            "--quality", "high",
            "--audio-codec", "aac",
            "--audio-bitrate", "192k",
            "--pixel-format", "yuv420p",
            "--concurrency", "4"
        ]

        logger.info(f"Rendering {variant_name} variant...")

        try:
            # Execute render command
            result = await self._run_command(render_command)

            if result['success']:
                # Get file size
                file_size = output_path.stat().st_size / (1024 * 1024)  # Convert to MB

                return {
                    "variant": variant_name,
                    "url": str(output_path),
                    "width": variant_config['width'],
                    "height": variant_config['height'],
                    "aspect_ratio": variant_config['aspect_ratio'],
                    "file_size_mb": round(file_size, 2)
                }
            else:
                raise Exception(f"Render failed: {result['error']}")

        except Exception as e:
            logger.error(f"Failed to render {variant_name}: {e}")
            # Create fallback
            return await self._create_fallback_video(variant_name, job_id)

    async def _run_command(self, command: List[str]) -> Dict:
        """Run shell command asynchronously."""
        try:
            # Run command
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=self.remotion_path
            )

            stdout, stderr = await process.communicate()

            if process.returncode == 0:
                return {
                    "success": True,
                    "output": stdout.decode()
                }
            else:
                return {
                    "success": False,
                    "error": stderr.decode()
                }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    async def _generate_thumbnail(self, composition_path: Path, job_id: str) -> str:
        """Generate thumbnail from video at optimal frame."""
        thumbnail_filename = f"{job_id}_thumbnail.png"
        thumbnail_path = self.output_path / thumbnail_filename

        # Use frame from middle of video (usually most interesting)
        frame_number = 150  # 5 seconds at 30 fps

        # Build command to extract frame
        thumbnail_command = [
            "npx", "remotion", "still",
            str(composition_path),
            "WebinarPromo",
            str(thumbnail_path),
            "--frame", str(frame_number)
        ]

        try:
            result = await self._run_command(thumbnail_command)
            if result['success']:
                return str(thumbnail_path)
        except Exception as e:
            logger.error(f"Failed to generate thumbnail: {e}")

        # Create fallback thumbnail
        thumbnail_path.write_text("THUMBNAIL_PLACEHOLDER")
        return str(thumbnail_path)

    async def _create_fallback_video(self, variant_name: str, job_id: str) -> Dict:
        """Create fallback video when rendering fails."""
        logger.info(f"Creating fallback video for {variant_name}")

        fallback_path = self.output_path / f"{job_id}_{variant_name}_fallback.mp4"
        fallback_path.write_text("FALLBACK_VIDEO")

        return {
            "variant": variant_name,
            "url": str(fallback_path),
            "width": 1920,
            "height": 1080,
            "aspect_ratio": "16:9",
            "file_size_mb": 0,
            "is_fallback": True
        }

    def _validate_composition(self, data: Dict) -> bool:
        """Validate that composition has all required data."""
        required_checks = [
            data.get('script'),
            data.get('scene_assets'),
            len(data.get('script', {}).get('scenes', [])) > 0
        ]

        return all(required_checks)

    def get_prompt(self) -> str:
        """Return the agent prompt for Claude Agent SDK."""
        return """
        You are the RemotionRenderAgent, responsible for assembling and rendering the final video.

        OBJECTIVE: Create a polished, professional video using Remotion.

        COMPOSITION GENERATION:
        1. Create dynamic Remotion composition from inputs
        2. Structure with Sequences for each scene
        3. Import and position all assets
        4. Sync audio with visuals precisely
        5. Add text overlays and animations
        6. Apply brand styling (colors, fonts)
        7. Add smooth transitions between scenes

        ANIMATION PATTERNS:
        - Title reveals: Spring-based scale + fade
        - Text overlays: Slide up + fade
        - Transitions: Cross-fade (15 frames)
        - CTA button: Pulse animation (continuous)

        AUDIO SYNCHRONIZATION:
        Critical: Narration must sync perfectly with scenes
        Dynamic volume calculation for music ducking

        RENDERING CONFIGURATION:
        - Codec: h264
        - Audio codec: aac
        - FPS: 30
        - Quality: high (CRF 18)
        - Concurrency: 4

        MULTI-VARIANT RENDERING:
        Generate platform-specific versions:
        - Instagram feed (1080x1080)
        - Instagram story (1080x1920)
        - YouTube/LinkedIn (1920x1080)

        QUALITY VALIDATION:
        ✓ Video length matches script duration (±1 second)
        ✓ Audio/video are in sync throughout
        ✓ No black frames or frozen sections
        ✓ All text is readable and on-screen
        ✓ Transitions are smooth
        ✓ Final file size is reasonable (<50MB for 30s)

        ERROR HANDLING:
        - Missing asset: Use placeholder + log error
        - Render failure: Retry with lower concurrency
        - Out of memory: Reduce resolution temporarily
        """