# Advanced Speech-to-Text Transcription Tool

A comprehensive Python-based speech-to-text transcription system with multiple recognition engines, real-time processing, and advanced features.

## 🚀 Features

### Core Functionality
- **Multiple Recognition Engines**: Google Speech Recognition, OpenAI Whisper, Azure Speech, IBM Watson
- **Real-time microphone recording**: Live audio capture with voice activity detection
- **Advanced audio file transcription**: Support for WAV, MP3, M4A, FLAC, and more
- **Multiple language support**: 10+ languages including English, Spanish, French, German, Japanese, Chinese
- **Smart audio preprocessing**: Noise reduction, normalization, and silence trimming

### Advanced Features
- **Voice Activity Detection (VAD)**: Automatic start/stop recording based on speech detection
- **Text Analysis**: Sentiment analysis, language detection, word count, speaking rate estimation
- **Session Management**: Save and load transcription sessions with timestamps
- **Real-time Streaming**: Continuous transcription with live results
- **Web Interface**: Beautiful HTML5 interface with WebSocket support
- **GUI Application**: Cross-platform desktop application with tkinter

### Technical Features
- **Audio Visualization**: Real-time waveform display
- **Multiple Export Formats**: Text, JSON, Word documents
- **WebSocket Server**: Network-based transcription service
- **Comprehensive Testing**: Unit tests and integration tests
- **Performance Optimization**: Efficient audio processing and memory management

## Requirements

- Python 3.8 or higher
- Microphone (for live recording)
- Internet connection (for Google Speech Recognition API)
- Optional: CUDA-compatible GPU (for faster Whisper processing)

## Installation

1. Clone or download this project to your local machine

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

**Note for Windows users**: If you encounter issues installing `pyaudio`, you may need to install it using conda or download a pre-compiled wheel:
```bash
# Using conda
conda install pyaudio

# Or download from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
```

**For Whisper support** (optional but recommended):
```bash
pip install openai-whisper
```

## Quick Start

### 1. Basic Command Line Interface
```bash
python speech_to_text_advanced.py
```

### 2. GUI Application
```bash
python gui_app.py
```

### 3. Web Interface
Start the WebSocket server:
```bash
python websocket_transcription.py server
```
Then open `web_interface.html` in your browser.

### 4. Real-time Client
```bash
python websocket_transcription.py
```

## Usage

### Command Line Interface

Execute the advanced script:
```bash
python speech_to_text_advanced.py
```

**Menu Options:**

1. **Record and transcribe (Google)** - Quick recording with Google Speech Recognition
2. **Record and transcribe (Whisper)** - High-accuracy transcription with OpenAI Whisper
3. **Transcribe file with preprocessing** - Advanced file processing with noise reduction
4. **Real-time transcription** - Continuous live transcription
5. **Analyze existing text** - Text analysis and insights
6. **Exit** - Quit the application

### GUI Application

Launch the graphical interface:
```bash
python gui_app.py
```

**Features:**
- **Engine Selection**: Choose between Google, Whisper, Azure, or Watson
- **Language Selection**: Support for 10+ languages
- **Recording Controls**: Adjustable duration and real-time feedback
- **File Upload**: Drag-and-drop audio file processing
- **Text Analysis**: Built-in sentiment and linguistic analysis
- **Export Options**: Save as text, Word document, or copy to clipboard

### Web Interface

1. **Start the WebSocket server:**
```bash
python websocket_transcription.py server
```

2. **Open web interface:**
Open `web_interface.html` in your web browser

**Web Features:**
- Real-time audio visualization
- Live transcription streaming
- Session statistics and timing
- Multiple export formats
- Responsive design for all devices

### API Usage

```python
from speech_to_text_advanced import AdvancedSpeechToTextConverter

# Initialize converter
converter = AdvancedSpeechToTextConverter()

# Record and transcribe from microphone
audio = converter.record_audio_advanced(duration=10, use_vad=True)
text = converter.transcribe_with_engine(audio, engine='whisper')
print(f"Transcribed: {text}")

# Transcribe file with preprocessing
text = converter.transcribe_file_advanced("audio.wav", engine='google', language='en-US')

# Analyze transcribed text
analysis = converter.analyze_text(text)
print(f"Word count: {analysis['Word Count']}")
print(f"Sentiment: {analysis['Sentiment Polarity']}")

# Save session
converter.save_session([{'text': text, 'timestamp': '2024-01-01T12:00:00'}])
```

### Recognition Engines

1. **Google Speech Recognition** (Default)
   - Fast and reliable
   - Requires internet connection
   - Good for general purposes

2. **OpenAI Whisper** (Recommended)
   - State-of-the-art accuracy
   - Works offline after model download
   - Multiple model sizes available
   - Excellent for noisy environments

3. **Azure Speech Services** (Enterprise)
   - Microsoft's cloud service
   - Custom models available
   - Requires API key

4. **IBM Watson** (Enterprise)
   - IBM's cloud service
   - Industry-specific models
   - Requires API credentials

### Supported Audio Formats

- **WAV** (recommended for best quality)
- **MP3** (widely supported)
- **M4A** (Apple format)
- **FLAC** (lossless compression)
- **OGG** (open source format)
- **Any format supported by FFmpeg**

### Language Codes

Common language codes for transcription:
- `en-US` - English (US)
- `en-GB` - English (UK)
- `es-ES` - Spanish (Spain)
- `fr-FR` - French (France)
- `de-DE` - German (Germany)
- `it-IT` - Italian (Italy)
- `pt-BR` - Portuguese (Brazil)
- `ja-JP` - Japanese
- `ko-KR` - Korean
- `zh-CN` - Chinese (Simplified)

## Usage as a Module

You can also import and use the `SpeechToTextConverter` class in your own projects:

```python
from speech_to_text import SpeechToTextConverter

# Initialize converter
converter = SpeechToTextConverter()

# Record and transcribe from microphone
audio = converter.record_audio(duration=5)
text = converter.transcribe_audio(audio)
print(f"Transcribed: {text}")

# Transcribe from file
text = converter.transcribe_audio_file("path/to/audio.wav")
print(f"Transcribed: {text}")

# Save transcription
converter.save_transcription(text, "output.txt")
```

## Troubleshooting

### Common Issues

1. **"No module named 'pyaudio'"**
   - Install pyaudio using conda or download pre-compiled wheel for Windows
   - On Linux: `sudo apt-get install portaudio19-dev python3-pyaudio`

2. **"Could not understand the audio"**
   - Ensure clear speech and minimal background noise
   - Check microphone settings
   - Try recording in a quieter environment

3. **"Error with the speech recognition service"**
   - Check internet connection
   - Google Speech Recognition API might be temporarily unavailable

4. **Audio file not supported**
   - Convert your audio file to WAV format
   - Ensure the file path is correct

### Performance Tips

- Use WAV format for best results
- Record in quiet environments
- Speak clearly and at moderate speed
- Ensure stable internet connection for transcription

## Dependencies

- `speechrecognition`: Main speech recognition library
- `pyaudio`: Audio input/output
- `pydub`: Audio file format conversion

## License

This project is open source and available under the MIT License.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.
