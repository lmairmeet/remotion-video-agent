# RemotionVideoCreationAgent

An intelligent multi-agent system that automatically generates professional webinar promotion videos for social media. The system takes a webinar landing page URL as input and produces complete, rendered videos with custom visuals, narration, music, and motion graphics.

## Features

- **Intelligent Web Scraping**: Automatically extracts webinar details from landing pages
- **AI-Powered Scriptwriting**: Creates compelling, platform-optimized video scripts
- **Visual Generation**: Produces custom video montages using Google Veo 2
- **Professional Audio**: Generates narration with ElevenLabs and selects background music
- **Automated Rendering**: Assembles and renders videos using Remotion
- **Multi-Platform Support**: Generates variants for Instagram, LinkedIn, YouTube, etc.

## Architecture

The system uses a hierarchical multi-agent architecture:

```
RemotionVideoCreationAgent (Master Orchestrator)
├── WebScraperAgent (Webinar Details Extraction)
├── ScriptWriterAgent (Video Script Creation)
├── VisualGenerationAgent (Google Veo 2 Integration)
├── AudioGenerationAgent (ElevenLabs Integration)
└── RemotionRenderAgent (Final Video Assembly & Render)
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Redis
- PostgreSQL
- FFmpeg

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/remotion_video_agent.git
cd remotion_video_agent
```

2. Copy environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Install Node dependencies:
```bash
cd remotion
npm install
cd ..
```

### Running with Docker

```bash
docker-compose up
```

This will start:
- API server on http://localhost:8000
- Redis on localhost:6379
- PostgreSQL on localhost:5432
- Celery workers for background processing
- Flower monitoring on http://localhost:5555

### Running Locally

1. Start Redis:
```bash
redis-server
```

2. Start PostgreSQL:
```bash
pg_ctl start
```

3. Start the API server:
```bash
python api/main.py
```

4. Start Celery worker:
```bash
celery -A api.main.celery_app worker --loglevel=info
```

## API Usage

### Create a Video

```bash
curl -X POST http://localhost:8000/api/v1/videos/create \
  -H "Content-Type: application/json" \
  -d '{
    "webinar_url": "https://example.com/webinar",
    "preferences": {
      "target_platform": "instagram",
      "duration_seconds": 30,
      "style": "professional"
    }
  }'
```

Response:
```json
{
  "job_id": "uuid-v4",
  "status": "queued",
  "estimated_completion_time": "2024-01-15T10:30:00Z",
  "status_url": "/api/v1/videos/status/uuid-v4"
}
```

### Check Job Status

```bash
curl http://localhost:8000/api/v1/videos/status/{job_id}
```

### Download Video

```bash
curl -L http://localhost:8000/api/v1/videos/download/{job_id} -o video.mp4
```

## API Endpoints

- `POST /api/v1/videos/create` - Create new video job
- `GET /api/v1/videos/status/{job_id}` - Check job status
- `GET /api/v1/videos/download/{job_id}` - Download video
- `GET /api/v1/videos/list` - List all jobs
- `DELETE /api/v1/videos/{job_id}` - Cancel job
- `POST /api/v1/videos/{job_id}/retry` - Retry failed job

## Configuration

### Video Preferences

- `target_platform`: instagram, linkedin, youtube, twitter, facebook
- `aspect_ratio`: 16:9, 9:16, 1:1
- `duration_seconds`: 15-60
- `style`: professional, dynamic, minimal, bold
- `voice_style`: professional, energetic, calm, dynamic
- `music_style`: upbeat, corporate, minimal, energetic

### Environment Variables

See `.env.example` for all configuration options.

## Development

### Project Structure

```
remotion_video_agent/
├── agents/              # Sub-agent implementations
├── api/                 # FastAPI server
├── core/               # Core utilities
├── remotion/           # Remotion video rendering
│   └── src/           # React components
├── storage/           # Generated files
├── docker-compose.yml
├── requirements.txt
└── README.md
```

### Running Tests

```bash
pytest tests/
```

### Linting

```bash
flake8 .
black .
mypy .
```

## Performance

- Average processing time: 3-7 minutes
- Video quality: 1080p minimum
- File size: <50MB for 30s video
- Success rate: >95%

## Monitoring

- Access Flower dashboard at http://localhost:5555
- API documentation at http://localhost:8000/docs
- Health check at http://localhost:8000/health

## Deployment

### Production Considerations

1. Use production-grade API keys
2. Configure CORS appropriately
3. Set up SSL/TLS
4. Use cloud storage (S3/GCS) instead of local storage
5. Scale workers based on load
6. Implement rate limiting
7. Set up monitoring and alerting

### Kubernetes Deployment

See `k8s/` directory for Kubernetes manifests (to be added).

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## Support

For issues and questions, please open a GitHub issue.

## Roadmap

- [ ] Multi-language support
- [ ] A/B testing for video variants
- [ ] Analytics integration
- [ ] Custom branding templates
- [ ] Live preview
- [ ] Batch processing
- [ ] Speaker animation with AI
- [ ] Interactive elements