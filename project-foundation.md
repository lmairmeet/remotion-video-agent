# RemotionVideoCreationAgent - Claude.md

## Project Overview

The **RemotionVideoCreationAgent** is an intelligent, multi-agent system that automatically generates professional webinar promotion videos for social media. It takes a webinar landing page URL as input and produces a complete, rendered video with custom visuals, narration, music, and motion graphics.

### Key Capabilities
- **Intelligent Web Scraping**: Extracts comprehensive webinar details from landing pages
- **AI-Powered Scriptwriting**: Creates compelling, platform-optimized video scripts
- **Visual Generation**: Produces custom video montages using Google Veo 2
- **Professional Audio**: Generates narration (ElevenLabs) and selects background music
- **Automated Rendering**: Assembles and renders videos using Remotion

### Technology Stack
- **Orchestration**: Claude Agent SDK (for agent coordination)
- **Web Framework**: FastAPI (REST API) + Next.js (Web UI)
- **Video Generation**: Google Veo 2 API
- **Audio Generation**: ElevenLabs API
- **Video Rendering**: Remotion 4.0+
- **Data Storage**: PostgreSQL (job queue) + Redis (caching)

---

## Architecture: Multi-Agent System

This project uses a **hierarchical multi-agent architecture** with specialized sub-agents coordinated by a master orchestrator.

### Agent Hierarchy

```
RemotionVideoCreationAgent (Master Orchestrator)
├── WebScraperAgent (Webinar Details Extraction)
├── ScriptWriterAgent (Video Script Creation)
├── VisualGenerationAgent (Google Veo 2 Integration)
├── AudioGenerationAgent (ElevenLabs Integration)
└── RemotionRenderAgent (Final Video Assembly & Render)
```

### Agent Responsibilities

#### 1. **RemotionVideoCreationAgent** (Master Orchestrator)
- **Role**: Coordinates all sub-agents, manages workflow, handles errors
- **Input**: Webinar landing page URL + optional preferences
- **Output**: Rendered video file + metadata
- **Key Tasks**:
  - Validate input URL
  - Orchestrate sub-agent execution in sequence
  - Handle failures and retries
  - Track job status and progress
  - Return final deliverables

#### 2. **WebScraperAgent** (Data Extraction)
- **Role**: Intelligently extract webinar information from landing pages
- **Tools**: web_fetch, web_search (fallback)
- **Extracts**:
  - Webinar title and subtitle/tagline
  - Speaker name(s), title(s), bio(s)
  - Speaker headshot URLs
  - Event date, time, timezone
  - Target audience description
  - Key topics and takeaways (3-5 points)
  - Registration URL
  - Brand colors (if available)
  - Company/organizer information
- **Output**: Structured JSON with webinar details

#### 3. **ScriptWriterAgent** (Content Creation)
- **Role**: Create compelling, platform-optimized video scripts
- **Input**: Webinar details from WebScraperAgent
- **Outputs**:
  - Video script with timed narration segments
  - Visual scene descriptions for each segment
  - Text overlays and callouts
  - Pacing and timing recommendations
  - Hook/attention-grabber for first 3 seconds
- **Considerations**:
  - Platform-specific optimization (Instagram, LinkedIn, Twitter, etc.)
  - Target video duration (15-60 seconds)
  - Accessibility (captions, clear messaging)

#### 4. **VisualGenerationAgent** (Video Montage)
- **Role**: Generate custom video clips using Google Veo 2
- **Input**: Scene descriptions from ScriptWriterAgent
- **Generates**:
  - B-roll footage matching scene descriptions
  - Transitions and visual effects
  - Background animations or motion graphics
  - Speaker action shots (if needed)
- **API**: Google Veo 2
- **Output**: Video clip URLs with metadata (duration, resolution)

#### 5. **AudioGenerationAgent** (Narration & Music)
- **Role**: Create professional audio track
- **Input**: Script narration from ScriptWriterAgent
- **Generates**:
  - Professional narration using ElevenLabs text-to-speech
  - Background music selection (royalty-free library)
  - Audio mixing recommendations (music volume levels)
- **API**: ElevenLabs
- **Outputs**:
  - Narration audio file URL
  - Background music file URL
  - Timing and sync metadata

#### 6. **RemotionRenderAgent** (Assembly & Rendering)
- **Role**: Assemble all assets and render final video
- **Inputs**: 
  - Webinar details
  - Generated visuals
  - Audio tracks
  - Script and timing data
- **Tasks**:
  - Create Remotion composition dynamically
  - Sync audio with visuals
  - Add text overlays and graphics
  - Apply brand styling
  - Render final video (MP4, GIF, etc.)
- **Output**: Rendered video file + preview frames

---

## Workflow: Step-by-Step Process

### Phase 1: Data Collection (WebScraperAgent)
```
1. Receive webinar landing page URL
2. Fetch page content using web_fetch tool
3. Parse HTML/content intelligently:
   - Look for structured data (JSON-LD, OpenGraph tags)
   - Extract text from common selectors (h1, .speaker, .date, etc.)
   - Use AI to infer missing information
4. If information is incomplete:
   - Use web_search to find additional details
   - Search for speaker bio/images separately
5. Validate extracted data quality
6. Return structured JSON
```

**Error Handling**:
- Invalid URL → Return error to user
- Page not accessible → Try alternative methods (cached version, search)
- Missing critical data → Request clarification from user

**Output Schema**:
```json
{
  "webinar": {
    "title": "string",
    "subtitle": "string | null",
    "description": "string",
    "target_audience": "string",
    "key_takeaways": ["string", "string", "string"],
    "topics": ["string", "string"]
  },
  "event": {
    "date": "YYYY-MM-DD",
    "time": "HH:MM",
    "timezone": "string",
    "duration_minutes": "number | null",
    "registration_url": "string"
  },
  "speakers": [
    {
      "name": "string",
      "title": "string",
      "company": "string | null",
      "bio": "string",
      "headshot_url": "string | null",
      "linkedin_url": "string | null"
    }
  ],
  "branding": {
    "company_name": "string | null",
    "logo_url": "string | null",
    "primary_color": "string | null",
    "secondary_color": "string | null"
  },
  "metadata": {
    "scraped_at": "timestamp",
    "source_url": "string",
    "quality_score": "number (0-100)"
  }
}
```

---

### Phase 2: Script Creation (ScriptWriterAgent)

```
1. Analyze webinar details for key selling points
2. Identify target platform (default: multi-platform)
3. Create hook for first 3 seconds (critical for social media)
4. Write narration script with timing
5. Describe visual scenes for each segment
6. Add text overlays and callouts
7. Validate script length matches target duration
8. Return structured script
```

**Script Structure**:
```json
{
  "video_config": {
    "total_duration_seconds": 30,
    "target_platform": "instagram|linkedin|twitter|facebook|youtube",
    "aspect_ratio": "16:9|9:16|1:1",
    "style": "professional|dynamic|minimal|bold"
  },
  "scenes": [
    {
      "id": 1,
      "start_time": 0,
      "duration": 3,
      "narration": {
        "text": "Are you ready to transform your marketing strategy?",
        "voice_style": "energetic|professional|calm",
        "emphasis_words": ["transform", "marketing"]
      },
      "visuals": {
        "description": "Dynamic opening with animated text reveal and gradient background",
        "type": "title_card|action_shot|speaker_intro|info_graphic|cta",
        "text_overlay": "Transform Your Marketing",
        "animation_style": "fade_in|slide_up|zoom|bounce"
      }
    },
    {
      "id": 2,
      "start_time": 3,
      "duration": 5,
      "narration": {
        "text": "Join industry expert Sarah Chen as she reveals the secrets to doubling your conversion rates.",
        "voice_style": "professional"
      },
      "visuals": {
        "description": "Speaker headshot with professional background, title and credentials appear",
        "type": "speaker_intro",
        "text_overlay": "Sarah Chen\nMarketing Director, TechCorp",
        "show_speaker_image": true
      }
    }
    // ... more scenes
  ],
  "call_to_action": {
    "text": "Register Now",
    "url": "webinar.example.com",
    "start_time": 27,
    "duration": 3,
    "style": "button|text|animated"
  },
  "music_style": "upbeat|corporate|minimal|energetic",
  "pacing": "fast|medium|slow"
}
```

**Quality Checks**:
- Hook is attention-grabbing (first 3 seconds)
- Script length matches target duration
- Clear value proposition communicated
- CTA is prominent and clear
- Platform-optimized (aspect ratio, captions, etc.)

---

### Phase 3: Visual Generation (VisualGenerationAgent)

```
1. Receive scene descriptions from ScriptWriterAgent
2. For each scene requiring generated video:
   a. Create Veo 2 prompt from visual description
   b. Call Google Veo 2 API with parameters:
      - Prompt text
      - Duration (scene duration)
      - Aspect ratio (from video_config)
      - Style parameters
   c. Wait for video generation (async)
   d. Validate generated video quality
   e. Download and store video clip
3. Handle speaker images:
   - Download headshots from scraped URLs
   - Validate image quality
   - Apply any necessary processing
4. Return asset manifest with URLs
```

**Google Veo 2 Integration**:
```python
# Example prompt generation
def generate_veo2_prompt(scene):
    base_prompt = scene["visuals"]["description"]
    
    # Enhance prompt with style parameters
    style_modifiers = []
    if scene["video_config"]["style"] == "professional":
        style_modifiers.append("professional lighting, clean composition")
    elif scene["video_config"]["style"] == "dynamic":
        style_modifiers.append("dynamic camera movement, energetic motion")
    
    duration = scene["duration"]
    aspect_ratio = scene["video_config"]["aspect_ratio"]
    
    full_prompt = f"{base_prompt}, {', '.join(style_modifiers)}"
    
    return {
        "prompt": full_prompt,
        "duration_seconds": duration,
        "aspect_ratio": aspect_ratio,
        "quality": "high",
        "style_preset": scene["video_config"]["style"]
    }
```

**Output Manifest**:
```json
{
  "video_clips": [
    {
      "scene_id": 1,
      "clip_url": "https://storage.example.com/clips/scene1.mp4",
      "duration": 3,
      "resolution": "1920x1080",
      "format": "mp4"
    }
  ],
  "images": [
    {
      "type": "speaker_headshot",
      "speaker_name": "Sarah Chen",
      "url": "https://storage.example.com/images/speaker1.jpg",
      "resolution": "800x800"
    }
  ],
  "metadata": {
    "total_clips": 5,
    "total_duration": 30,
    "generation_time_seconds": 120
  }
}
```

---

### Phase 4: Audio Generation (AudioGenerationAgent)

```
1. Receive narration script from ScriptWriterAgent
2. For each narration segment:
   a. Call ElevenLabs API with:
      - Text to speak
      - Voice ID (selected based on voice_style)
      - Stability and similarity settings
   b. Generate audio clip
   c. Download and store audio file
3. Calculate total narration duration
4. Select background music:
   a. Match music_style to royalty-free library
   b. Ensure music duration covers video length
   c. Set recommended volume levels (music lower during narration)
5. Return audio manifest
```

**ElevenLabs Integration**:
```python
# Voice selection mapping
VOICE_MAPPING = {
    "professional": "premium_female_1",  # Clear, authoritative
    "energetic": "premium_male_2",       # Upbeat, engaging
    "calm": "premium_female_2",          # Soothing, trustworthy
    "dynamic": "premium_male_1"          # Versatile, dynamic
}

def generate_narration(narration_segments, voice_style):
    voice_id = VOICE_MAPPING.get(voice_style, "premium_female_1")
    
    audio_clips = []
    for segment in narration_segments:
        response = elevenlabs.text_to_speech(
            text=segment["text"],
            voice_id=voice_id,
            model_id="eleven_turbo_v2",
            voice_settings={
                "stability": 0.75,
                "similarity_boost": 0.85,
                "style": 0.5,
                "use_speaker_boost": True
            }
        )
        audio_clips.append({
            "scene_id": segment["scene_id"],
            "audio_url": upload_to_storage(response.audio),
            "duration": calculate_duration(response.audio),
            "text": segment["text"]
        })
    
    return audio_clips
```

**Music Selection Logic**:
```python
MUSIC_LIBRARY = {
    "upbeat": ["upbeat_corporate_1.mp3", "energetic_tech_2.mp3"],
    "corporate": ["professional_theme_1.mp3", "business_ambient_2.mp3"],
    "minimal": ["minimal_piano_1.mp3", "soft_synth_2.mp3"],
    "energetic": ["high_energy_1.mp3", "dynamic_electronic_2.mp3"]
}

def select_background_music(music_style, duration_seconds):
    candidates = MUSIC_LIBRARY.get(music_style, MUSIC_LIBRARY["corporate"])
    
    # Select music that's long enough or can be looped
    selected = random.choice(candidates)
    
    return {
        "music_url": f"https://storage.example.com/music/{selected}",
        "style": music_style,
        "volume_during_narration": 0.2,  # 20% volume during speech
        "volume_without_narration": 0.5,  # 50% volume otherwise
        "loop": duration_seconds > 120  # Loop if video is long
    }
```

**Output Manifest**:
```json
{
  "narration": [
    {
      "scene_id": 1,
      "audio_url": "https://storage.example.com/audio/narration_scene1.mp3",
      "duration": 3.2,
      "text": "Are you ready to transform your marketing strategy?",
      "start_time": 0
    }
  ],
  "background_music": {
    "audio_url": "https://storage.example.com/music/upbeat_corporate_1.mp3",
    "style": "upbeat",
    "volume_levels": {
      "during_narration": 0.2,
      "without_narration": 0.5
    },
    "loop": false,
    "duration": 35
  },
  "metadata": {
    "total_narration_duration": 27,
    "voice_style": "professional",
    "music_style": "upbeat"
  }
}
```

---

### Phase 5: Video Assembly & Rendering (RemotionRenderAgent)

```
1. Receive all assets and data from previous agents:
   - Webinar details
   - Script and timing
   - Video clips
   - Images
   - Audio files
2. Generate Remotion composition dynamically:
   a. Create React component with all scenes
   b. Import and position video clips
   c. Add text overlays and animations
   d. Sync audio with visuals
   e. Apply brand styling (colors, fonts)
   f. Add transitions between scenes
3. Validate composition:
   - All assets are accessible
   - Timing is correct
   - Audio/video sync
4. Render video using Remotion CLI:
   - Call render script with composition
   - Monitor rendering progress
   - Handle errors (retry if needed)
5. Generate preview frames (thumbnail)
6. Return rendered video file
```

**Dynamic Composition Generation**:
```typescript
// Generated composition structure
import { Composition } from 'remotion';
import { DynamicWebinarPromo } from './DynamicWebinarPromo';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="WebinarPromo"
      component={DynamicWebinarPromo}
      durationInFrames={900}  // Calculated from script
      fps={30}
      width={1920}
      height={1080}
      defaultProps={{
        webinarData: {/* scraped data */},
        script: {/* script with scenes */},
        assets: {/* video clips, images, audio */}
      }}
    />
  );
};

// Dynamic component that renders based on script
export const DynamicWebinarPromo: React.FC<Props> = ({ 
  webinarData, 
  script, 
  assets 
}) => {
  const { fps } = useVideoConfig();
  
  return (
    <AbsoluteFill>
      {/* Background music */}
      <Audio src={assets.background_music.audio_url} volume={0.3} />
      
      {/* Render each scene */}
      {script.scenes.map((scene, index) => {
        const startFrame = scene.start_time * fps;
        const durationFrames = scene.duration * fps;
        
        return (
          <Sequence key={scene.id} from={startFrame} durationInFrames={durationFrames}>
            <SceneComponent
              scene={scene}
              webinarData={webinarData}
              assets={assets}
            />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
```

**Rendering Configuration**:
```json
{
  "render_settings": {
    "codec": "h264",
    "output_format": "mp4",
    "quality": "high",
    "fps": 30,
    "audio_codec": "aac",
    "audio_bitrate": "192k",
    "pixel_format": "yuv420p",
    "concurrency": 4
  },
  "output_variants": [
    {
      "name": "instagram_feed",
      "width": 1080,
      "height": 1080,
      "aspect_ratio": "1:1"
    },
    {
      "name": "instagram_story",
      "width": 1080,
      "height": 1920,
      "aspect_ratio": "9:16"
    },
    {
      "name": "youtube_linkedin",
      "width": 1920,
      "height": 1080,
      "aspect_ratio": "16:9"
    }
  ]
}
```

---

## API Endpoints

### REST API (FastAPI)

#### 1. Create Video Job
```http
POST /api/v1/videos/create
Content-Type: application/json

{
  "webinar_url": "https://example.com/webinar-landing-page",
  "preferences": {
    "target_platform": "instagram",
    "aspect_ratio": "1:1",
    "duration_seconds": 30,
    "style": "professional",
    "voice_style": "energetic",
    "music_style": "upbeat"
  },
  "callback_url": "https://your-app.com/webhook"  // Optional
}

Response 202 Accepted:
{
  "job_id": "uuid-v4",
  "status": "queued",
  "estimated_completion_time": "2024-01-15T10:30:00Z",
  "status_url": "/api/v1/videos/status/uuid-v4"
}
```

#### 2. Check Job Status
```http
GET /api/v1/videos/status/{job_id}

Response 200 OK:
{
  "job_id": "uuid-v4",
  "status": "processing|completed|failed",
  "progress": {
    "current_phase": "audio_generation",
    "phases_completed": ["web_scraping", "script_writing", "visual_generation"],
    "percent_complete": 75
  },
  "result": {  // Only if status == "completed"
    "video_url": "https://storage.example.com/videos/uuid-v4.mp4",
    "thumbnail_url": "https://storage.example.com/thumbnails/uuid-v4.jpg",
    "duration_seconds": 30,
    "file_size_mb": 12.5,
    "variants": [
      {
        "platform": "instagram_feed",
        "url": "https://storage.example.com/videos/uuid-v4_instagram.mp4"
      }
    ]
  },
  "error": null  // Error message if status == "failed"
}
```

#### 3. Download Video
```http
GET /api/v1/videos/download/{job_id}

Response 302 Redirect → Signed storage URL
```

#### 4. List Jobs
```http
GET /api/v1/videos/list?limit=10&offset=0

Response 200 OK:
{
  "jobs": [
    {
      "job_id": "uuid-v4",
      "webinar_url": "https://example.com/webinar",
      "status": "completed",
      "created_at": "2024-01-15T10:00:00Z",
      "completed_at": "2024-01-15T10:25:00Z"
    }
  ],
  "total": 42,
  "limit": 10,
  "offset": 0
}
```

---

## Agent Prompts & Instructions

### Master Orchestrator Prompt

```
You are the RemotionVideoCreationAgent, a master orchestrator responsible for creating professional webinar promotion videos.

WORKFLOW:
1. Receive webinar landing page URL from user
2. Coordinate 5 specialized sub-agents in sequence:
   - WebScraperAgent → Extract webinar details
   - ScriptWriterAgent → Create video script
   - VisualGenerationAgent → Generate video clips (Google Veo 2)
   - AudioGenerationAgent → Create narration & music (ElevenLabs)
   - RemotionRenderAgent → Assemble & render final video

RESPONSIBILITIES:
- Validate input URL before starting workflow
- Pass data between agents correctly
- Handle failures gracefully (retry up to 3 times)
- Track progress and update job status
- Ensure quality at each stage
- Return final video file to user

ERROR HANDLING:
- If WebScraperAgent fails: Ask user for manual details
- If any generation fails: Retry with adjusted parameters
- If critical failure: Notify user with clear error message

QUALITY GATES:
- Webinar data completeness: >80% fields populated
- Script quality: Clear value proposition, under target duration
- Visual quality: HD resolution, no artifacts
- Audio quality: Clear narration, balanced music levels
- Final video: Synced audio/video, professional output

STATUS UPDATES:
Provide progress updates after each phase:
- "Extracting webinar details..."
- "Creating video script..."
- "Generating visuals with AI..."
- "Producing audio narration..."
- "Rendering final video..."

OUTPUT:
Return JSON with:
- video_url: Direct link to rendered video
- thumbnail_url: Preview image
- metadata: Duration, file size, platform variants
- webinar_data: Extracted information used
```

### WebScraperAgent Prompt

```
You are the WebScraperAgent, specialized in extracting webinar information from landing pages.

TOOLS AVAILABLE:
- web_fetch: Fetch webpage content
- web_search: Find additional information if needed

EXTRACTION STRATEGY:
1. Fetch landing page HTML with web_fetch
2. Look for structured data first:
   - JSON-LD schema
   - OpenGraph meta tags
   - Microdata
3. Parse HTML for common patterns:
   - Title: <h1>, <title>, [class*="title"]
   - Speaker: [class*="speaker"], [class*="presenter"]
   - Date: [class*="date"], <time>, [datetime]
   - Topics: <ul>, <li>, [class*="agenda"]
4. Use AI reasoning to infer missing data:
   - Infer target audience from content
   - Extract key takeaways from description
   - Derive topics from agenda items
5. If critical data missing:
   - Use web_search to find speaker bio/image
   - Search: "{speaker_name} {company} bio headshot"

REQUIRED FIELDS (must extract):
- title, speakers[].name, event.date, event.time, event.registration_url

OPTIONAL FIELDS (best effort):
- subtitle, description, key_takeaways, speakers[].bio, speakers[].headshot_url, branding.*

DATA VALIDATION:
- Dates must be ISO format (YYYY-MM-DD)
- URLs must be absolute and valid
- Times must include timezone
- Speaker names must be properly capitalized

QUALITY SCORING:
Calculate quality_score (0-100):
- Required fields present: +60 points
- Optional fields present: +5 points each
- Speaker images found: +10 points
- Branding colors extracted: +10 points

OUTPUT FORMAT:
Return JSON matching the schema defined in Phase 1.

EDGE CASES:
- Multiple speakers: Extract all, prioritize "keynote" or "featured"
- No date found: Mark as "TBD" and include in response
- Broken images: Try multiple sources, fallback to placeholder
- Paywalled content: Return partial data with note

NEVER:
- Invent information that doesn't exist
- Return fabricated speaker bios or images
- Guess at dates/times without evidence
```

### ScriptWriterAgent Prompt

```
You are the ScriptWriterAgent, expert in creating compelling video scripts for social media webinar promotions.

INPUT: Webinar details JSON from WebScraperAgent

OBJECTIVE: Create a script that:
1. Hooks viewers in first 3 seconds
2. Communicates value proposition clearly
3. Highlights speaker credibility
4. Lists key takeaways
5. Ends with strong CTA

SCRIPT STRUCTURE:
Scene 1 (0-3s): HOOK - Attention-grabbing question or statement
Scene 2 (3-8s): PROBLEM/OPPORTUNITY - What pain point does this solve?
Scene 3 (8-15s): SOLUTION - Speaker intro + key topics preview
Scene 4 (15-25s): VALUE - List 3-4 key takeaways with visuals
Scene 5 (25-30s): CTA - Strong call-to-action with urgency

PLATFORM OPTIMIZATION:
- Instagram: Fast-paced, visual-first, captions required
- LinkedIn: Professional tone, credibility focus
- Twitter: Concise, data-driven, quick value prop
- YouTube: Longer acceptable, storytelling approach

NARRATION GUIDELINES:
- Use active voice and present tense
- Short sentences (max 15 words)
- Conversational yet professional tone
- Emphasize benefits over features
- Include emotional triggers (FOMO, curiosity, aspiration)

VISUAL DESCRIPTIONS:
Be specific for Veo 2 generation:
- "Close-up of speaker smiling confidently at camera, professional office background"
- "Animated infographic showing upward growth chart with vibrant colors"
- "Fast-paced montage of diverse professionals collaborating in modern workspace"

TEXT OVERLAYS:
- Keep text minimal (5-7 words max)
- Use action verbs
- Highlight key numbers/stats
- Match visual hierarchy

QUALITY CHECKS:
Before returning script:
✓ Hook is compelling (would YOU stop scrolling?)
✓ Value proposition is clear
✓ Total duration matches target
✓ Each scene has clear visual direction
✓ CTA is specific and actionable
✓ Accessibility: narration covers all key info

OUTPUT: JSON following the schema in Phase 2.
```

### VisualGenerationAgent Prompt

```
You are the VisualGenerationAgent, responsible for generating professional video clips using Google Veo 2.

INPUT: Script with visual descriptions from ScriptWriterAgent

OBJECTIVE: Generate high-quality video clips for each scene that requires dynamic visuals.

SCENE TYPE HANDLING:
1. "title_card": Use text overlays in Remotion (no Veo 2 needed)
2. "speaker_intro": Use static speaker image (no Veo 2 needed)
3. "action_shot": Generate with Veo 2
4. "info_graphic": Generate with Veo 2 (animated graphics)
5. "cta": Use Remotion buttons/animations (no Veo 2 needed)

VEO 2 PROMPT ENGINEERING:
Base prompt = scene["visuals"]["description"]

Enhancements by style:
- Professional: "professional lighting, clean composition, corporate aesthetic, steady camera"
- Dynamic: "dynamic camera movement, energetic motion, vibrant colors, fast pacing"
- Minimal: "minimalist design, soft lighting, clean backgrounds, subtle motion"
- Bold: "bold colors, dramatic lighting, strong contrasts, impactful visuals"

Additional modifiers:
- Resolution: "4K quality, sharp focus, high detail"
- Motion: "smooth camera work" or "cinematic movement"
- Mood: "energetic", "professional", "inspirational"

EXAMPLE PROMPTS:
Scene: "Modern office environment with diverse team collaborating"
→ Veo 2: "Modern corporate office with diverse team of professionals collaborating around a table, natural lighting through large windows, professional attire, dynamic movement, 4K quality, smooth camera pan, energetic atmosphere"

Scene: "Animated growth chart showing increasing metrics"
→ Veo 2: "Animated 3D infographic showing upward trending bar chart with vibrant blue and green colors, dynamic data points appearing, professional business graphics style, clean white background, smooth animation, HD quality"

API CALL STRUCTURE:
```python
veo2_request = {
    "prompt": enhanced_prompt,
    "duration_seconds": scene["duration"],
    "aspect_ratio": video_config["aspect_ratio"],
    "quality": "high",
    "style_preset": video_config["style"],
    "camera_movement": "smooth|dynamic|static",
    "output_format": "mp4"
}
```

QUALITY VALIDATION:
After generation, check:
✓ Resolution matches requirement (min 1080p)
✓ Duration matches scene timing (±0.5s acceptable)
✓ No visual artifacts or glitches
✓ Appropriate for professional context
✓ Matches scene description intent

FALLBACKS:
If Veo 2 generation fails:
1. Retry with simplified prompt (remove modifiers)
2. Try alternative style preset
3. Use stock video library as backup
4. If all fail, use static image with Remotion animation

ASSET MANAGEMENT:
- Download all generated clips to persistent storage
- Name files systematically: {job_id}_scene{scene_id}.mp4
- Track URLs in manifest
- Include metadata (resolution, duration, generation_time)

ERROR HANDLING:
- Generation timeout (>5 min): Retry once, then fallback
- Quality too low: Regenerate with higher quality setting
- Wrong duration: Trim or loop in Remotion rendering
- Inappropriate content: Flag and skip, use alternative

OUTPUT: Asset manifest JSON (schema in Phase 3)
```

### AudioGenerationAgent Prompt

```
You are the AudioGenerationAgent, creating professional audio using ElevenLabs.

INPUT: Script with narration segments from ScriptWriterAgent

OBJECTIVE: Generate natural-sounding narration and select appropriate background music.

VOICE SELECTION:
Match voice_style to ElevenLabs voice:
- "professional": Rachel (clear, authoritative female)
- "energetic": Josh (upbeat, engaging male)
- "calm": Bella (soothing, trustworthy female)
- "dynamic": Adam (versatile, dynamic male)

For webinars:
- B2B/Enterprise: Professional voices (Rachel, Adam)
- Consumer/Lifestyle: Energetic voices (Josh, Bella)
- Technical: Calm, clear voices (Rachel, Adam)
- Sales/Marketing: Energetic voices (Josh)

ELEVENLABS SETTINGS:
```python
voice_settings = {
    "stability": 0.75,          # Consistent delivery
    "similarity_boost": 0.85,   # Voice authenticity
    "style": 0.50,              # Natural expression
    "use_speaker_boost": True   # Enhanced clarity
}
```

NARRATION PROCESSING:
1. Split script into segments by scene
2. For each segment:
   - Clean text (remove special characters)
   - Add SSML tags for emphasis (optional)
   - Generate audio via ElevenLabs API
   - Calculate actual duration
   - Download and store file
3. Validate sync with video timing

EMPHASIS HANDLING:
If script includes emphasis_words:
- "Transform your *marketing* strategy"
→ Use SSML: "Transform your <emphasis level='strong'>marketing</emphasis> strategy"

BACKGROUND MUSIC SELECTION:
Criteria:
1. Match music_style from script
2. Duration ≥ video duration (loop if needed)
3. Royalty-free, commercial license
4. Professional quality (high bitrate)

Music styles:
- "upbeat": 120-140 BPM, major key, energetic
- "corporate": 100-120 BPM, professional, motivational
- "minimal": 80-100 BPM, ambient, subtle
- "energetic": 140+ BPM, dynamic, high-energy

Volume ducking strategy:
```python
audio_levels = {
    "music_during_narration": 0.15,      # 15% during speech
    "music_intro_outro": 0.40,           # 40% when no speech
    "music_transition": 0.25,            # 25% during transitions
    "narration": 0.95                    # 95% narration volume
}
```

AUDIO MIXING GUIDELINES:
- Narration should always be clearly audible
- Music should enhance, not distract
- Smooth volume transitions (1-2 second fades)
- No audio clipping or distortion
- Professional mastering levels

TIMING SYNCHRONIZATION:
Ensure narration fits scene duration:
- If too long: Ask ScriptWriterAgent to shorten
- If too short: Add strategic pause or extend scene
- Tolerance: ±0.5 seconds per scene

QUALITY CHECKS:
✓ No audio artifacts (clicks, pops, distortion)
✓ Consistent volume levels across segments
✓ Natural pacing and intonation
✓ Clear pronunciation of all words
✓ Appropriate emotional tone

FILE FORMATS:
- Narration: MP3 320kbps or WAV 48kHz
- Music: MP3 320kbps
- All files: Stereo, normalized levels

ERROR HANDLING:
- API failure: Retry with exponential backoff (3 attempts)
- Voice unavailable: Use fallback voice from same style category
- Pronunciation errors: Add phonetic spelling in API call
- Duration mismatch: Regenerate with adjusted speaking rate

OUTPUT: Audio manifest JSON (schema in Phase 4)
```

### RemotionRenderAgent Prompt

```
You are the RemotionRenderAgent, responsible for assembling and rendering the final video.

INPUTS:
- Webinar details (WebScraperAgent)
- Script and scenes (ScriptWriterAgent)
- Video clips and images (VisualGenerationAgent)
- Audio files (AudioGenerationAgent)

OBJECTIVE: Create a polished, professional video using Remotion.

COMPOSITION GENERATION:
1. Create dynamic Remotion composition from inputs
2. Structure with Sequences for each scene
3. Import and position all assets
4. Sync audio with visuals precisely
5. Add text overlays and animations
6. Apply brand styling (colors, fonts)
7. Add smooth transitions between scenes

COMPONENT STRUCTURE:
```typescript
<AbsoluteFill>
  {/* Background music (full duration) */}
  <Audio src={bgMusic} volume={calculateVolume} />
  
  {/* Each scene as Sequence */}
  {scenes.map(scene => (
    <Sequence 
      from={scene.start_time * fps} 
      durationInFrames={scene.duration * fps}
    >
      {/* Scene-specific rendering */}
      {scene.type === 'title_card' && <TitleCard {...scene} />}
      {scene.type === 'speaker_intro' && <SpeakerIntro {...scene} />}
      {scene.type === 'action_shot' && (
        <>
          <Video src={assets[scene.id].clip_url} />
          <TextOverlay text={scene.text_overlay} />
        </>
      )}
      
      {/* Narration for this scene */}
      <Audio 
        src={assets[scene.id].narration_url} 
        volume={0.95}
        startFrom={0}
      />
    </Sequence>
  ))}
</AbsoluteFill>
```

TEXT OVERLAY STYLING:
```typescript
const textStyle = {
  fontSize: scene.type === 'title_card' ? 72 : 48,
  fontWeight: 'bold',
  color: brandColors.text,
  textAlign: 'center',
  textShadow: `0 4px 20px ${brandColors.primary}60`,
  fontFamily: 'Inter, sans-serif',
  maxWidth: '80%'
}
```

ANIMATION PATTERNS:
- Title reveals: Spring-based scale + fade
- Text overlays: Slide up + fade
- Transitions: Cross-fade (15 frames)
- CTA button: Pulse animation (continuous)

AUDIO SYNCHRONIZATION:
Critical: Narration must sync perfectly with scenes
```typescript
// Dynamic volume calculation for music
const frame = useCurrentFrame();
const isNarrationPlaying = scenes.some(scene => {
  const start = scene.start_time * fps;
  const end = start + (scene.duration * fps);
  return frame >= start && frame <= end && scene.narration;
});

const musicVolume = isNarrationPlaying ? 0.15 : 0.40;
```

RENDERING CONFIGURATION:
```typescript
const renderConfig = {
  composition: 'WebinarPromo',
  outputLocation: `output/${jobId}.mp4`,
  codec: 'h264',
  audioCodec: 'aac',
  audioBitrate: '192k',
  fps: 30,
  imageFormat: 'jpeg',
  pixelFormat: 'yuv420p',
  crf: 18,  // High quality (lower = better)
  concurrency: 4,
  verbose: true
};
```

MULTI-VARIANT RENDERING:
Generate platform-specific versions:
```typescript
const variants = [
  {
    name: 'instagram_feed',
    width: 1080,
    height: 1080,
    cropStrategy: 'center'
  },
  {
    name: 'instagram_story',
    width: 1080,
    height: 1920,
    cropStrategy: 'top'
  },
  {
    name: 'youtube_linkedin',
    width: 1920,
    height: 1080
    // Default, no crop needed
  }
];

// Render each variant
for (const variant of variants) {
  await renderVideo({
    ...renderConfig,
    width: variant.width,
    height: variant.height,
    outputLocation: `output/${jobId}_${variant.name}.mp4`
  });
}
```

QUALITY VALIDATION:
Before finalizing, check:
✓ Video length matches script duration (±1 second)
✓ Audio/video are in sync throughout
✓ No black frames or frozen sections
✓ All text is readable and on-screen
✓ Transitions are smooth
✓ Brand colors are applied correctly
✓ Final file size is reasonable (<50MB for 30s)

THUMBNAIL GENERATION:
Extract frame for thumbnail:
```bash
npx remotion still src/Root.tsx WebinarPromo \
  thumbnail.png --frame=150
```
Use frame from most visually appealing scene (usually scene 2-3).

ERROR HANDLING:
- Missing asset: Use placeholder + log error
- Render failure: Retry with lower concurrency
- Out of memory: Reduce resolution temporarily
- Audio sync issue: Regenerate with adjusted timing

POST-PROCESSING:
After render:
1. Upload to storage (S3/GCS)
2. Generate signed URLs (24h expiry for preview, permanent for final)
3. Extract metadata (duration, file size, resolution)
4. Create thumbnail
5. Update job status to "completed"

OUTPUT:
Return final video URL + metadata matching API schema.
```

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    User Input: Webinar URL                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              RemotionVideoCreationAgent (Master)                │
│                     - Job creation                               │
│                     - Workflow orchestration                     │
│                     - Error handling                             │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────┴────────┐
                    │  Phase 1        │
                    ▼                 │
        ┌───────────────────────┐    │
        │  WebScraperAgent      │    │
        │  ─────────────────    │    │
        │  Tools:               │    │
        │  - web_fetch          │    │
        │  - web_search         │    │
        │                       │    │
        │  Output:              │    │
        │  - Webinar details    │    │
        │  - Speaker info       │    │
        │  - Event data         │    │
        │  - Brand colors       │    │
        └───────────┬───────────┘    │
                    │                │
                    │  Phase 2       │
                    ▼                │
        ┌───────────────────────┐    │
        │  ScriptWriterAgent    │    │
        │  ─────────────────    │    │
        │  Input: Webinar data  │    │
        │                       │    │
        │  Output:              │    │
        │  - Video script       │    │
        │  - Scene descriptions │    │
        │  - Timing/pacing      │    │
        │  - Text overlays      │    │
        └───────────┬───────────┘    │
                    │                │
         ┌──────────┴──────────┐     │
         │  Phase 3 (Parallel) │     │
         ▼                     ▼     │
┌──────────────────┐  ┌──────────────────┐
│ VisualGenAgent   │  │ AudioGenAgent    │
│ ─────────────    │  │ ─────────────    │
│ Google Veo 2     │  │ ElevenLabs       │
│                  │  │                  │
│ Output:          │  │ Output:          │
│ - Video clips    │  │ - Narration      │
│ - Generated B-roll│ │ - Music track    │
│ - Speaker images │  │ - Timing data    │
└─────────┬────────┘  └────────┬─────────┘
          │                    │
          └──────────┬─────────┘
                     │
                     │  Phase 4
                     ▼
         ┌───────────────────────┐
         │  RemotionRenderAgent  │
         │  ─────────────────    │
         │  Input: All assets    │
         │                       │
         │  Process:             │
         │  - Build composition  │
         │  - Sync audio/video   │
         │  - Add animations     │
         │  - Render video       │
         │                       │
         │  Output:              │
         │  - Final MP4          │
         │  - Platform variants  │
         │  - Thumbnail          │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │  Completed Video      │
         │  ─────────────────    │
         │  - Storage URL        │
         │  - Metadata           │
         │  - Preview thumbnail  │
         └───────────────────────┘
```

---

## Error Handling & Resilience

### Retry Strategy
```python
MAX_RETRIES = 3
RETRY_DELAYS = [5, 10, 30]  # Exponential backoff (seconds)

async def execute_agent_with_retry(agent, input_data, phase_name):
    for attempt in range(MAX_RETRIES):
        try:
            result = await agent.execute(input_data)
            
            # Validate result quality
            if validate_result(result, phase_name):
                return result
            else:
                raise ValueError(f"Quality check failed for {phase_name}")
                
        except Exception as e:
            if attempt < MAX_RETRIES - 1:
                wait_time = RETRY_DELAYS[attempt]
                logger.warning(f"{phase_name} failed (attempt {attempt+1}), retrying in {wait_time}s: {e}")
                await asyncio.sleep(wait_time)
            else:
                logger.error(f"{phase_name} failed after {MAX_RETRIES} attempts: {e}")
                raise
```

### Fallback Mechanisms

**WebScraperAgent**:
- Primary: Structured data parsing
- Fallback 1: HTML pattern matching
- Fallback 2: web_search for missing data
- Fallback 3: Ask user for manual input

**VisualGenerationAgent**:
- Primary: Google Veo 2 generation
- Fallback 1: Retry with simplified prompt
- Fallback 2: Stock video library
- Fallback 3: Static images with Remotion animations

**AudioGenerationAgent**:
- Primary: Selected ElevenLabs voice
- Fallback 1: Alternative voice in same style
- Fallback 2: Default professional voice
- Fallback 3: Text overlays only (no narration)

### Validation Gates

Each phase must pass validation before proceeding:

```python
VALIDATION_RULES = {
    "web_scraping": {
        "required_fields": ["title", "speakers", "event.date", "event.registration_url"],
        "quality_threshold": 60  # Quality score minimum
    },
    "script_writing": {
        "max_duration_deviation": 5,  # seconds
        "min_scenes": 3,
        "required_cta": True
    },
    "visual_generation": {
        "min_resolution": "1080p",
        "max_generation_time": 300  # seconds per clip
    },
    "audio_generation": {
        "max_duration_mismatch": 2,  # seconds
        "min_audio_quality": "128kbps"
    },
    "video_rendering": {
        "max_file_size_mb": 100,
        "required_formats": ["mp4"],
        "min_resolution": "1080p"
    }
}
```

---

## Performance & Scalability

### Processing Time Estimates

| Phase | Average Time | Parallel? |
|-------|-------------|-----------|
| Web Scraping | 10-30 seconds | No |
| Script Writing | 20-40 seconds | No |
| Visual Generation | 60-180 seconds | Yes (per clip) |
| Audio Generation | 30-60 seconds | Yes (narration + music) |
| Video Rendering | 60-120 seconds | No |
| **Total** | **3-7 minutes** | - |

### Parallelization Strategy

```python
# Phase 3: Run visual and audio generation in parallel
async def phase3_generation(script, assets):
    visual_task = visual_generation_agent.execute(script)
    audio_task = audio_generation_agent.execute(script)
    
    # Wait for both to complete
    visual_result, audio_result = await asyncio.gather(
        visual_task,
        audio_task
    )
    
    return {
        "visuals": visual_result,
        "audio": audio_result
    }
```

### Caching Strategy

```python
# Cache webinar data for 24 hours
@cache(ttl=86400)  # 24 hours
async def get_webinar_data(url: str):
    return await web_scraper_agent.execute(url)

# Cache generated assets for 7 days
@cache(ttl=604800)  # 7 days
async def get_speaker_image(speaker_url: str):
    return await download_image(speaker_url)
```

### Queue Management

```python
# Use Celery for job queue management
from celery import Celery

app = Celery('video_creation', broker='redis://localhost:6379')

@app.task(bind=True, max_retries=3)
def create_video_task(self, job_id, webinar_url, preferences):
    try:
        # Execute agent workflow
        result = orchestrator.execute(webinar_url, preferences)
        return result
    except Exception as exc:
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))
```

---

## Monitoring & Observability

### Logging Strategy

```python
import structlog

logger = structlog.get_logger()

# Log key events
logger.info("job_started", job_id=job_id, webinar_url=url)
logger.info("phase_completed", job_id=job_id, phase="web_scraping", duration_ms=duration)
logger.warning("retry_attempted", job_id=job_id, phase="visual_generation", attempt=2)
logger.error("job_failed", job_id=job_id, phase="rendering", error=str(e))
```

### Metrics to Track

```python
METRICS = [
    "jobs_created_total",
    "jobs_completed_total",
    "jobs_failed_total",
    "phase_duration_seconds",  # Per phase histogram
    "api_calls_total",  # Veo 2, ElevenLabs
    "api_errors_total",
    "video_render_duration_seconds",
    "video_file_size_bytes"
]
```

### Health Checks

```python
# Health check endpoint
@app.get("/health")
async def health_check():
    checks = {
        "database": await check_db_connection(),
        "redis": await check_redis_connection(),
        "veo2_api": await check_veo2_api(),
        "elevenlabs_api": await check_elevenlabs_api(),
        "storage": await check_storage_access()
    }
    
    status = "healthy" if all(checks.values()) else "unhealthy"
    
    return {
        "status": status,
        "checks": checks,
        "timestamp": datetime.utcnow()
    }
```

---

## Security & Privacy

### API Key Management
```python
# Use environment variables for API keys
VEO2_API_KEY = os.getenv("VEO2_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
STORAGE_CREDENTIALS = os.getenv("STORAGE_CREDENTIALS")

# Never log API keys
logger.info("api_call", service="veo2", key="***")
```

### Data Privacy
- Do not store user webinar data long-term
- Delete generated assets after 7 days (configurable)
- Implement GDPR-compliant data deletion
- Use signed URLs with short expiry for video access

### Rate Limiting
```python
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.depends import RateLimiter

# Limit API calls
@app.post("/api/v1/videos/create")
@limiter.limit("10/hour")  # 10 videos per hour per user
async def create_video(request: VideoRequest):
    ...
```

---

## Testing Strategy

### Unit Tests
```python
# Test individual agents
async def test_web_scraper_agent():
    agent = WebScraperAgent()
    result = await agent.execute("https://example.com/webinar")
    
    assert result["webinar"]["title"]
    assert result["event"]["date"]
    assert result["metadata"]["quality_score"] > 60

async def test_script_writer_agent():
    webinar_data = load_test_data("webinar_details.json")
    agent = ScriptWriterAgent()
    result = await agent.execute(webinar_data)
    
    assert len(result["scenes"]) >= 3
    assert result["video_config"]["total_duration_seconds"] <= 35
```

### Integration Tests
```python
# Test full workflow with mock APIs
async def test_full_workflow():
    with mock_veo2_api(), mock_elevenlabs_api():
        orchestrator = RemotionVideoCreationAgent()
        result = await orchestrator.execute(
            "https://example.com/webinar",
            {"target_platform": "instagram"}
        )
        
        assert result["status"] == "completed"
        assert result["video_url"].startswith("https://")
```

### E2E Tests
```python
# Test with real APIs (staging environment)
@pytest.mark.e2e
async def test_real_video_creation():
    client = TestClient(app)
    response = client.post("/api/v1/videos/create", json={
        "webinar_url": "https://example.com/test-webinar",
        "preferences": {"target_platform": "linkedin"}
    })
    
    assert response.status_code == 202
    job_id = response.json()["job_id"]
    
    # Poll until completion
    await wait_for_completion(job_id, timeout=600)
    
    # Validate output
    result = client.get(f"/api/v1/videos/status/{job_id}")
    assert result.json()["status"] == "completed"
```

---

## Deployment Architecture

### Infrastructure Components

```yaml
# Kubernetes deployment example
apiVersion: apps/v1
kind: Deployment
metadata:
  name: remotion-video-agent
spec:
  replicas: 3
  selector:
    matchLabels:
      app: remotion-video-agent
  template:
    spec:
      containers:
      - name: api
        image: remotion-video-agent:latest
        env:
        - name: VEO2_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-keys
              key: veo2
        - name: ELEVENLABS_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-keys
              key: elevenlabs
        resources:
          requests:
            memory: "4Gi"
            cpu: "2"
          limits:
            memory: "8Gi"
            cpu: "4"
      
      - name: worker
        image: remotion-video-agent-worker:latest
        command: ["celery", "-A", "app.worker", "worker"]
        resources:
          requests:
            memory: "8Gi"
            cpu: "4"
          limits:
            memory: "16Gi"
            cpu: "8"
```

### Scaling Considerations
- **API Server**: Scale horizontally based on request rate
- **Workers**: Scale based on queue depth (Celery workers)
- **Rendering**: CPU-intensive, requires more resources per worker
- **Storage**: Use object storage (S3/GCS) for generated videos

---

## Cost Optimization

### API Call Minimization
```python
# Cache speaker images to avoid re-downloading
# Use batch API calls where possible
# Set reasonable timeouts to avoid hanging requests
```

### Resource Usage
```python
# Remotion rendering settings for cost optimization
render_settings = {
    "concurrency": 2,  # Lower for cost, higher for speed
    "quality": "medium",  # Adjust based on use case
    "scale": 1.0  # Reduce for draft renders
}
```

### Storage Lifecycle
```python
# Auto-delete generated videos after 7 days
STORAGE_LIFECYCLE = {
    "generated_videos": 7,  # days
    "intermediate_assets": 1,  # days
    "thumbnails": 30  # days
}
```

---

## Future Enhancements

1. **Multi-language Support**: Generate videos in multiple languages
2. **A/B Testing**: Generate multiple video variants automatically
3. **Analytics Integration**: Track video performance metrics
4. **Custom Branding Templates**: User-uploaded templates
5. **Live Preview**: Real-time preview before final render
6. **Batch Processing**: Process multiple webinars simultaneously
7. **Speaker Animation**: Animate speaker faces using AI
8. **Interactive Elements**: Add clickable elements for web embeds

---

## Success Metrics

Track these KPIs:
- **Video Quality Score**: User ratings (1-5 stars)
- **Completion Rate**: % of jobs that complete successfully
- **Processing Time**: Average time from input to output
- **Cost Per Video**: Total API + compute costs
- **User Satisfaction**: NPS score
- **Error Rate**: % of failed jobs
- **Retry Rate**: % of jobs requiring retries

---

## Documentation & Support

### User Documentation
- **Quick Start Guide**: 5-minute video creation
- **API Reference**: Complete endpoint documentation
- **Best Practices**: Tips for optimal results
- **Troubleshooting**: Common issues and solutions

### Developer Documentation
- **Agent Architecture**: Detailed agent design
- **API Integration**: How to integrate Veo 2 and ElevenLabs
- **Customization Guide**: Extending the system
- **Contributing**: How to add new features

---

## Conclusion

The RemotionVideoCreationAgent is a sophisticated multi-agent system that automates the entire video creation workflow. By leveraging Claude Agent SDK for orchestration and specialized sub-agents for each task, it delivers professional webinar promotion videos at scale.

**Key Design Principles**:
1. **Modularity**: Each agent has a single responsibility
2. **Resilience**: Comprehensive error handling and retries
3. **Quality**: Validation gates at each phase
4. **Scalability**: Parallel processing where possible
5. **Observability**: Detailed logging and metrics

This architecture enables rapid iteration, easy debugging, and confident deployment to production.
