# SambaNova Whisper Integration with Browser Fallback

## Overview

This document describes the hybrid speech recognition system that combines SambaNova's Whisper large-v3 model with a browser-based fallback mechanism. The system is designed to provide reliable speech recognition even when the SambaNova API is unavailable.

## Architecture

### Primary System: SambaNova Whisper API

- **Model**: whisper-large-v3
- **Endpoint**: `/transcribe` (backend)
- **Audio Format**: WebM audio blob
- **Timeout**: 10 seconds per recording

### Fallback System: Browser Speech Recognition

- **API**: WebKit Speech Recognition (Chrome/Edge/Safari)
- **Language Support**: Based on browser capabilities
- **Audio Format**: Real-time audio stream
- **Features**: Continuous recognition, interim results disabled

## Implementation Details

### Frontend Flow (`App.jsx`)

1. **Primary Attempt**: SambaNova Whisper

   - Records audio using `MediaRecorder`
   - Sends audio blob to `/transcribe` endpoint
   - Handles successful transcription
   - Detects fallback messages and alerts user

2. **Fallback Trigger**: Browser Speech Recognition

   - API connection failures (404, network errors)
   - Service unavailable errors
   - Any other SambaNova-specific errors

3. **Fallback Implementation**:
   - Uses `webkitSpeechRecognition` API
   - Supports multiple error types with specific messages
   - Handles "aborted" errors gracefully (no alert)
   - Language selection based on `sourceLanguage` state

### Backend Flow (`sambanova_service.py`)

1. **Primary Endpoint**: `/transcribe`

   - Attempts to use SambaNova audio API
   - Handles 404 errors from audio endpoint
   - Falls back to mock transcription for demonstration

2. **Error Handling**:
   - 404 errors from audio endpoint
   - Network connectivity issues
   - API authentication failures
   - Returns user-friendly error messages

## Error Handling

### Frontend Error Types

| Error Type    | Source    | User Message                                                | Action            |
| ------------- | --------- | ----------------------------------------------------------- | ----------------- |
| 404 API Error | SambaNova | Silent fallback                                             | Switch to browser |
| Network Error | SambaNova | Silent fallback                                             | Switch to browser |
| No Speech     | Browser   | "No speech detected. Please try speaking again."            | Alert user        |
| Audio Capture | Browser   | "No microphone found or microphone access denied."          | Alert user        |
| Not Allowed   | Browser   | "Microphone access denied. Please allow microphone access." | Alert user        |
| Network       | Browser   | "Network error. Please check your internet connection."     | Alert user        |
| Aborted       | Browser   | None (console log)                                          | Silent recovery   |

### Backend Error Handling

```python
try:
    # Attempt SambaNova audio transcription
    response = requests.post(audio_api_url, files=files, headers=headers)
except Exception as e:
    logger.warning(f"SambaNova audio API failed: {str(e)}")
    # Return fallback response
    return {
        "text": "This is a sample transcription for demonstration purposes...",
        "message": "Note: Using demonstration mode"
    }
```

## Testing Instructions

### Test Primary System (SambaNova)

1. Ensure backend is running with valid API key
2. Click microphone button in main app
3. Speak clearly for 3-5 seconds
4. Check browser console for "Sending audio to SambaNova Whisper API"

### Test Fallback System (Browser)

1. Temporarily disable SambaNova API (comment out in backend)
2. Click microphone button in main app
3. Speak clearly
4. Should automatically use browser recognition
5. Check console for "Using browser speech recognition fallback"

### Test Error Handling

1. **No Microphone**: Disconnect microphone and try recording
2. **No Speech**: Click record but don't speak (browser timeout)
3. **Permission Denied**: Block microphone access in browser settings
4. **Network Issues**: Disconnect internet during recording

## Configuration Requirements

### Environment Variables (`.env`)

```bash
SAMBANOVA_API_KEY=your_api_key_here
SAMBANOVA_API_URL=https://api.sambanova.ai/v1/chat/completions
SAMBANOVA_AUDIO_API_URL=https://api.sambanova.ai/v1/audio/transcriptions
```

### Browser Requirements

- **Chrome**: Full support for both systems
- **Edge**: Full support for both systems
- **Safari**: Full support for both systems
- **Firefox**: Limited support (no webkitSpeechRecognition)

## Benefits

1. **Reliability**: Dual system ensures speech recognition always works
2. **Accuracy**: SambaNova Whisper provides superior transcription
3. **Compatibility**: Browser fallback ensures broad browser support
4. **User Experience**: Seamless fallback without user intervention
5. **Error Recovery**: Comprehensive error handling and user feedback

## Future Improvements

1. **Local Whisper**: Implement local Whisper model for true offline capability
2. **Multiple Providers**: Add support for Google Speech, Azure, etc.
3. **Audio Quality**: Implement noise reduction and audio preprocessing
4. **Language Detection**: Automatic language detection for better accuracy
5. **Progressive Enhancement**: Gradual degradation based on available services

## Known Limitations

1. **Browser Support**: webkitSpeechRecognition not available in all browsers
2. **Mock Transcription**: Current fallback uses demonstration text
3. **Audio Format**: Limited to WebM format for SambaNova
4. **Timeout Handling**: Fixed 10-second timeout may be too short for some users
5. **Language Support**: Browser recognition limited by browser capabilities
