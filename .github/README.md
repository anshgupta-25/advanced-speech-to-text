# 🎤 Advanced Speech-to-Text Transcription Project

**A comprehensive, multi-engine speech-to-text transcription platform with real-time processing and multiple user interfaces.**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)](https://github.com/yourusername/advanced-speech-to-text)

## 🚀 Features

### Recognition Engines
- **Google Speech Recognition** - Fast, cloud-based transcription
- **OpenAI Whisper** - State-of-the-art offline transcription
- **Azure Speech Services** - Enterprise-grade recognition (configurable)
- **IBM Watson** - Industry-specific models (configurable)

### User Interfaces
- **Command Line Interface** - Full-featured menu-driven CLI
- **Desktop GUI Application** - User-friendly tkinter interface
- **Web Interface** - Modern HTML5 with real-time features
- **WebSocket API** - Network-based transcription service

### Advanced Features
- 🎯 **Voice Activity Detection (VAD)** - Smart recording start/stop
- 🔊 **Audio Preprocessing** - Noise reduction and normalization
- 📊 **Text Analysis** - Sentiment analysis, language detection, statistics
- 🌍 **Multi-language Support** - 10+ languages including English, Spanish, French, German, Japanese, Chinese
- 💾 **Session Management** - Save and load transcription sessions
- 📄 **Multiple Export Formats** - Text, JSON, Word documents
- ⚡ **Real-time Processing** - Live transcription with streaming

## 🎯 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/advanced-speech-to-text.git
cd advanced-speech-to-text
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Choose Your Interface

**Basic Command Line:**
```bash
python speech_to_text.py
```

**Advanced Command Line:**
```bash
python speech_to_text_advanced.py
```

**Desktop GUI:**
```bash
python simple_gui.py
```

**Web Interface:**
```bash
# Terminal 1: Start server
python websocket_transcription.py server

# Terminal 2: Open web_interface.html in browser
```

## 📋 Requirements

- **Python 3.8+**
- **Microphone** (for live recording)
- **Internet connection** (for Google Speech Recognition)
- **Optional:** CUDA-compatible GPU (for faster Whisper processing)

## 🛠️ Installation

### Windows
```bash
# Install Python dependencies
pip install -r requirements.txt

# For PyAudio issues on Windows:
conda install pyaudio
# OR download wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
```

### macOS/Linux
```bash
# Install system dependencies
sudo apt-get install portaudio19-dev python3-pyaudio  # Ubuntu/Debian
brew install portaudio  # macOS

# Install Python dependencies
pip install -r requirements.txt
```

### Optional: Whisper Support
```bash
pip install openai-whisper
```

## 📖 Usage Examples

### Python API
```python
from speech_to_text_advanced import AdvancedSpeechToTextConverter

# Initialize converter
converter = AdvancedSpeechToTextConverter()

# Record and transcribe
audio = converter.record_audio_advanced(duration=10, use_vad=True)
text = converter.transcribe_with_engine(audio, engine='whisper')
print(f"Transcribed: {text}")

# Analyze text
analysis = converter.analyze_text(text)
print(f"Sentiment: {analysis['Sentiment Polarity']}")
```

### Command Line
```bash
# Basic transcription
python speech_to_text.py

# Advanced options
python speech_to_text_advanced.py
# Choose from menu: record live, transcribe file, real-time mode, etc.
```

### GUI Application
```bash
python simple_gui.py
# User-friendly interface with drag-and-drop file support
```

## 🧪 Testing

Run the comprehensive test suite:
```bash
python test_advanced.py
```

## 📁 Project Structure

```
advanced-speech-to-text/
├── speech_to_text.py              # Original basic implementation
├── speech_to_text_advanced.py     # Advanced multi-engine version
├── simple_gui.py                  # Desktop GUI application
├── websocket_transcription.py     # WebSocket server and client
├── web_interface.html             # Modern web interface
├── test_advanced.py               # Comprehensive test suite
├── requirements.txt               # Python dependencies
├── README.md                      # Complete documentation
├── LICENSE                        # MIT License
└── .github/                       # GitHub specific files
```

## 🌟 Key Features Breakdown

### Audio Processing
- **Voice Activity Detection** reduces processing of silence
- **Noise Reduction** improves recognition accuracy
- **Format Support** for WAV, MP3, M4A, FLAC, OGG
- **Real-time Streaming** with chunked processing

### Text Analysis
- **Sentiment Analysis** for emotional tone detection
- **Language Detection** with automatic identification
- **Statistics** including word count, speaking rate
- **Key Phrase Extraction** for important terms

### Export Options
- Plain text files (.txt)
- JSON format with metadata
- Microsoft Word documents (.docx)
- Clipboard integration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenAI Whisper** for state-of-the-art speech recognition
- **Google Speech Recognition** for reliable cloud-based transcription
- **Python Speech Recognition Library** for the foundational framework
- **WebRTC VAD** for voice activity detection

## 📧 Support

If you encounter any issues or have questions:
- Open an [Issue](https://github.com/yourusername/advanced-speech-to-text/issues)
- Check the [Documentation](README.md)
- Review the [Test Suite](test_advanced.py)

---

**⭐ Star this repository if you find it useful!**
