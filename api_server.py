from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import io
import asyncio
from typing import Optional, List
import uvicorn

from enhanced_functions import TTSManager
from config import config

app = FastAPI(
    title="Multi-Platform TTS API",
    description="Advanced Text-to-Speech API with multiple providers",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize TTS Manager
tts_manager = TTSManager(config.config)

# Pydantic models
class TTSRequest(BaseModel):
    text: str
    voice: str
    provider: Optional[str] = None
    speed: Optional[float] = 1.0
    pitch: Optional[float] = 0.0
    format: Optional[str] = "mp3"

class BatchTTSRequest(BaseModel):
    texts: List[str]
    voice: str
    provider: Optional[str] = None
    speed: Optional[float] = 1.0
    pitch: Optional[float] = 0.0

class ProviderResponse(BaseModel):
    current: str
    available: List[str]
    voices: dict

# API Routes
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Multi-Platform TTS API",
        "version": "2.0.0",
        "providers": tts_manager.get_available_providers(),
        "current_provider": tts_manager.get_provider().name
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "providers": {
            name: "available" for name in tts_manager.get_available_providers()
        }
    }

@app.get("/providers", response_model=ProviderResponse)
async def get_providers():
    """Get available TTS providers and current provider"""
    return ProviderResponse(
        current=tts_manager.get_provider().name,
        available=tts_manager.get_available_providers(),
        voices=tts_manager.get_current_voices()
    )

@app.post("/providers/switch")
async def switch_provider(provider_name: str):
    """Switch to a different TTS provider"""
    if provider_name not in tts_manager.get_available_providers():
        raise HTTPException(
            status_code=400,
            detail=f"Provider '{provider_name}' not available. Available: {tts_manager.get_available_providers()}"
        )

    if tts_manager.set_provider(provider_name):
        return {
            "message": f"Successfully switched to {provider_name}",
            "current_provider": provider_name
        }
    else:
        raise HTTPException(status_code=500, detail="Failed to switch provider")

@app.get("/voices")
async def get_voices():
    """Get available voices for current provider"""
    voices_list = tts_manager.get_current_voices_list()
    voices_map = tts_manager.get_current_voices()

    return {
        "provider": tts_manager.get_provider().name,
        "voices_list": voices_list,
        "voices_map": voices_map,
        "total_voices": len(voices_list)
    }

@app.post("/tts")
async def text_to_speech(request: TTSRequest, background_tasks: BackgroundTasks):
    """Convert text to speech"""
    # Validate input
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    if len(request.text.encode('utf-8')) > config.get('tts.text_byte_limit', 300):
        raise HTTPException(
            status_code=400,
            detail=f"Text exceeds limit of {config.get('tts.text_byte_limit')} bytes"
        )

    # Switch provider if specified
    if request.provider and request.provider != tts_manager.get_provider().name.lower():
        if not tts_manager.set_provider(request.provider.lower()):
            raise HTTPException(status_code=400, detail=f"Provider '{request.provider}' not available")

    # Validate voice
    voices = tts_manager.get_current_voices()
    if request.voice not in voices:
        raise HTTPException(
            status_code=400,
            detail=f"Voice '{request.voice}' not available. Available: {list(voices.keys())}"
        )

    # Generate audio
    try:
        audio_data = await tts_manager.generate_audio(
            request.text,
            request.voice,
            speed=request.speed,
            pitch=request.pitch
        )

        if not audio_data:
            raise HTTPException(status_code=500, detail="Failed to generate audio")

        # Return audio file
        return StreamingResponse(
            io.BytesIO(audio_data),
            media_type=f"audio/{request.format}",
            headers={"Content-Disposition": f"attachment; filename=tts_output.{request.format}"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating audio: {str(e)}")

@app.post("/tts/batch")
async def batch_text_to_speech(request: BatchTTSRequest, background_tasks: BackgroundTasks):
    """Convert multiple texts to speech"""
    if len(request.texts) > 10:  # Limit batch size
        raise HTTPException(status_code=400, detail="Maximum 10 texts allowed per batch")

    # Switch provider if specified
    if request.provider and request.provider != tts_manager.get_provider().name.lower():
        if not tts_manager.set_provider(request.provider.lower()):
            raise HTTPException(status_code=400, detail=f"Provider '{request.provider}' not available")

    results = []
    for i, text in enumerate(request.texts):
        try:
            audio_data = await tts_manager.generate_audio(
                text,
                request.voice,
                speed=request.speed,
                pitch=request.pitch
            )

            if audio_data:
                results.append({
                    "index": i,
                    "status": "success",
                    "text": text,
                    "audio_size": len(audio_data)
                })
            else:
                results.append({
                    "index": i,
                    "status": "error",
                    "text": text,
                    "error": "Failed to generate audio"
                })

        except Exception as e:
            results.append({
                "index": i,
                "status": "error",
                "text": text,
                "error": str(e)
            })

    return {
        "results": results,
        "total_texts": len(request.texts),
        "successful": len([r for r in results if r["status"] == "success"]),
        "failed": len([r for r in results if r["status"] == "error"])
    }

@app.post("/preview/{voice}")
async def preview_voice(voice: str):
    """Preview a voice with sample text"""
    if voice not in tts_manager.get_current_voices():
        raise HTTPException(
            status_code=404,
            detail=f"Voice '{voice}' not found"
        )

    sample_text = "Hello, this is a preview of how this voice sounds."

    try:
        audio_data = await tts_manager.generate_audio(sample_text, voice)

        if not audio_data:
            raise HTTPException(status_code=500, detail="Failed to generate preview")

        return StreamingResponse(
            io.BytesIO(audio_data),
            media_type="audio/mp3",
            headers={"Content-Disposition": f"attachment; filename=preview_voice_{voice}.mp3"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating preview: {str(e)}")

@app.get("/stats")
async def get_stats():
    """Get API statistics"""
    return {
        "providers": {
            name: {
                "available": True,
                "voice_count": len(tts_manager.providers[name].get_available_voices())
            } for name in tts_manager.get_available_providers()
        },
        "current_provider": tts_manager.get_provider().name,
        "current_voices": len(tts_manager.get_current_voices()),
        "features": {
            "batch_processing": True,
            "voice_preview": True,
            "speed_control": True,
            "pitch_control": True if tts_manager.get_provider().name in ["google"] else False,
            "format_options": ["mp3"]
        }
    }

def main():
    """Main function to run the API server"""
    if not config.get('server.enabled', False):
        print("API server is disabled in configuration.")
        return

    host = config.get('server.host', '0.0.0.0')
    port = config.get('server.port', 8080)

    print(f"Starting TTS API server on {host}:{port}")
    print(f"Available providers: {tts_manager.get_available_providers()}")
    print(f"Current provider: {tts_manager.get_provider().name}")

    uvicorn.run(
        "api_server:app",
        host=host,
        port=port,
        reload=True,
        log_level=config.get('logging.level', 'info').lower()
    )

if __name__ == "__main__":
    main()