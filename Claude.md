# RemotionVideoCreationAgent - Claude Configuration

## Project Overview
An intelligent multi-agent system that automatically generates professional webinar promotion videos for social media. Takes a webinar landing page URL and produces complete, rendered videos with custom visuals, narration, music, and motion graphics using AI.

## System Architecture

### Master Orchestrator
- **RemotionVideoCreationAgent**: Coordinates all sub-agents and manages workflow

### Sub-Agents
1. **WebScraperAgent**: Extracts webinar details from landing pages
2. **ScriptWriterAgent**: Creates compelling video scripts
3. **VisualGenerationAgent**: Generates video clips using Google Veo 2
4. **AudioGenerationAgent**: Creates narration (ElevenLabs) and music
5. **RemotionRenderAgent**: Assembles and renders final video

## Key Technologies
- **Claude Agent SDK**: Agent orchestration
- **FastAPI**: REST API backend
- **Next.js**: Web UI frontend
- **Google Veo 2**: Video generation
- **ElevenLabs**: Voice synthesis
- **Remotion**: Video rendering
- **PostgreSQL**: Job queue
- **Redis**: Caching

## Agent Communication Flow
```
User Input (URL) → Master Orchestrator
    ↓
WebScraperAgent (Extract details)
    ↓
ScriptWriterAgent (Create script)
    ↓
[Parallel]
VisualGenerationAgent | AudioGenerationAgent
    ↓
RemotionRenderAgent (Final video)
    ↓
Output (MP4 + variants)
```

## API Endpoints

### Core Endpoints
- `POST /api/v1/videos/create` - Create new video job
- `GET /api/v1/videos/status/{job_id}` - Check job status
- `GET /api/v1/videos/download/{job_id}` - Download video
- `GET /api/v1/videos/list` - List all jobs

## Environment Variables
```bash
# API Keys
VEO2_API_KEY=your_google_veo2_key
ELEVENLABS_API_KEY=your_elevenlabs_key

# Database
DATABASE_URL=postgresql://user:password@localhost/remotion_agent
REDIS_URL=redis://localhost:6379

# Storage
STORAGE_BUCKET=remotion-videos
STORAGE_CREDENTIALS=base64_encoded_credentials

# Application
API_HOST=0.0.0.0
API_PORT=8000
WORKER_CONCURRENCY=4
```

## Quick Start

### 1. Install Dependencies
```bash
# Python dependencies
pip install -r requirements.txt

# Node dependencies for Remotion
cd remotion && npm install
```

### 2. Start Services
```bash
# Start Redis
redis-server

# Start PostgreSQL
pg_ctl start

# Start API server
python api/main.py

# Start Celery worker
celery -A core.worker worker --loglevel=info
```

### 3. Create a Video
```bash
curl -X POST http://localhost:8000/api/v1/videos/create \
  -H "Content-Type: application/json" \
  -d '{
    "webinar_url": "https://example.com/webinar",
    "preferences": {
      "target_platform": "instagram",
      "duration_seconds": 30
    }
  }'
```

## Agent Prompts

### WebScraperAgent
Extract comprehensive webinar information including title, speakers, date/time, key topics, and registration URL. Use structured data first, then HTML parsing, with web_search as fallback.

### ScriptWriterAgent
Create compelling 15-60 second video scripts with attention-grabbing hooks (first 3 seconds), clear value propositions, and strong CTAs. Optimize for target platform.

### VisualGenerationAgent
Generate professional video clips using Google Veo 2 based on scene descriptions. Handle speaker images, B-roll footage, and animated graphics.

### AudioGenerationAgent
Produce natural narration using ElevenLabs with appropriate voice styles. Select and mix background music with proper volume ducking.

### RemotionRenderAgent
Assemble all assets into final video using Remotion. Handle text overlays, transitions, audio sync, and multi-platform rendering.

## Quality Gates
- Webinar data completeness: >80%
- Script quality: Clear value prop, under target duration
- Visual quality: HD resolution, no artifacts
- Audio quality: Clear narration, balanced levels
- Final video: Synced audio/video, professional output

## Error Handling
- Retry failed operations up to 3 times with exponential backoff
- Fallback mechanisms for each agent
- Comprehensive logging and monitoring
- User notification on critical failures

## Performance Targets
- Total processing time: 3-7 minutes
- Video quality: 1080p minimum
- File size: <50MB for 30s video
- Success rate: >95%

## Development Notes
- Use parallel processing for visual and audio generation
- Cache webinar data for 24 hours
- Auto-delete videos after 7 days
- Implement rate limiting (10 videos/hour per user)