import speech_recognition as sr
import pyaudio
import wave
import os
import numpy as np
from pydub import AudioSegment
from pydub.playback import play
import threading
import queue
import time
import json
from datetime import datetime
import librosa
import soundfile as sf
import webrtcvad
import collections

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

try:
    from textblob import TextBlob
    import nltk
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

class AdvancedSpeechToTextConverter:
    def __init__(self):
        """Initialize the advanced speech recognition engine"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Load Whisper model if available
        self.whisper_model = None
        if WHISPER_AVAILABLE:
            try:
                print("Loading Whisper model...")
                self.whisper_model = whisper.load_model("base")
                print("Whisper model loaded successfully!")
            except Exception as e:
                print(f"Failed to load Whisper model: {e}")
        
        # Voice activity detection
        self.vad = webrtcvad.Vad(2)  # Aggressiveness level 0-3
        
        # Audio settings
        self.sample_rate = 16000
        self.frame_duration = 30  # ms
        
        # Adjust for ambient noise
        print("Adjusting for ambient noise... Please wait.")
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Ambient noise adjustment complete!")
        except Exception as e:
            print(f"Warning: Could not adjust for ambient noise: {e}")
    
    def record_audio_advanced(self, duration=5, use_vad=True):
        """
        Advanced audio recording with voice activity detection
        
        Args:
            duration (int): Maximum recording duration in seconds
            use_vad (bool): Use voice activity detection
        
        Returns:
            audio: Recorded audio data
        """
        try:
            print(f"Recording for up to {duration} seconds... Speak now!")
            
            if use_vad:
                return self._record_with_vad(duration)
            else:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
                print("Recording complete!")
                return audio
                
        except sr.WaitTimeoutError:
            print("No speech detected within the timeout period.")
            return None
        except Exception as e:
            print(f"Error recording audio: {e}")
            return None
    
    def _record_with_vad(self, max_duration):
        """Record audio with voice activity detection"""
        chunk_duration = 0.03  # 30ms chunks
        sample_rate = 16000
        chunk_size = int(sample_rate * chunk_duration)
        
        # Initialize audio stream
        p = pyaudio.PyAudio()
        stream = p.open(format=pyaudio.paInt16,
                       channels=1,
                       rate=sample_rate,
                       input=True,
                       frames_per_buffer=chunk_size)
        
        frames = []
        silent_chunks = 0
        max_silent_chunks = int(2.0 / chunk_duration)  # 2 seconds of silence
        
        print("Listening for speech...")
        start_time = time.time()
        
        try:
            while time.time() - start_time < max_duration:
                chunk = stream.read(chunk_size)
                frames.append(chunk)
                
                # Check for voice activity
                is_speech = self.vad.is_speech(chunk, sample_rate)
                
                if is_speech:
                    silent_chunks = 0
                    if len(frames) == 1:
                        print("Speech detected, recording...")
                else:
                    silent_chunks += 1
                    if len(frames) > 10 and silent_chunks > max_silent_chunks:
                        print("End of speech detected.")
                        break
            
            # Convert to audio data
            audio_data = b''.join(frames)
            
            # Create temporary file for speech_recognition
            temp_file = "temp_recording.wav"
            wf = wave.open(temp_file, 'wb')
            wf.setnchannels(1)
            wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
            wf.setframerate(sample_rate)
            wf.writeframes(audio_data)
            wf.close()
            
            # Load with speech_recognition
            with sr.AudioFile(temp_file) as source:
                audio = self.recognizer.record(source)
            
            # Clean up
            os.remove(temp_file)
            
            return audio
            
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()
    
    def transcribe_with_engine(self, audio, engine='google', language='en-US'):
        """
        Transcribe audio using specified engine
        
        Args:
            audio: Audio data to transcribe
            engine (str): Recognition engine ('google', 'whisper', 'azure', 'watson')
            language (str): Language code
        
        Returns:
            str: Transcribed text
        """
        if audio is None:
            return None
        
        try:
            print(f"Transcribing with {engine} engine...")
            
            if engine == 'google':
                return self._transcribe_google(audio, language)
            elif engine == 'whisper' and self.whisper_model:
                return self._transcribe_whisper(audio)
            elif engine == 'azure':
                return self._transcribe_azure(audio, language)
            elif engine == 'watson':
                return self._transcribe_watson(audio, language)
            else:
                # Fallback to Google
                return self._transcribe_google(audio, language)
                
        except Exception as e:
            print(f"Transcription error: {e}")
            return None
    
    def _transcribe_google(self, audio, language):
        """Transcribe using Google Speech Recognition"""
        return self.recognizer.recognize_google(audio, language=language)
    
    def _transcribe_whisper(self, audio):
        """Transcribe using OpenAI Whisper"""
        if not self.whisper_model:
            raise Exception("Whisper model not available")
        
        # Convert audio to numpy array
        temp_file = "temp_whisper.wav"
        with open(temp_file, "wb") as f:
            f.write(audio.get_wav_data())
        
        try:
            result = self.whisper_model.transcribe(temp_file)
            return result["text"].strip()
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)
    
    def _transcribe_azure(self, audio, language):
        """Transcribe using Azure Speech Services (placeholder)"""
        # This would require Azure Speech SDK
        # For now, fallback to Google
        print("Azure Speech not implemented, falling back to Google")
        return self._transcribe_google(audio, language)
    
    def _transcribe_watson(self, audio, language):
        """Transcribe using IBM Watson (placeholder)"""
        # This would require IBM Watson SDK
        # For now, fallback to Google
        print("Watson Speech not implemented, falling back to Google")
        return self._transcribe_google(audio, language)
    
    def transcribe_file_advanced(self, file_path, engine='google', language='en-US'):
        """
        Advanced file transcription with preprocessing
        
        Args:
            file_path (str): Path to audio file
            engine (str): Recognition engine
            language (str): Language code
        
        Returns:
            str: Transcribed text
        """
        try:
            # Preprocess audio file
            processed_file = self.preprocess_audio(file_path)
            
            if engine == 'whisper' and self.whisper_model:
                result = self.whisper_model.transcribe(processed_file)
                text = result["text"].strip()
            else:
                # Use speech_recognition library
                with sr.AudioFile(processed_file) as source:
                    audio = self.recognizer.record(source)
                text = self.transcribe_with_engine(audio, engine, language)
            
            # Clean up temporary file if created
            if processed_file != file_path and os.path.exists(processed_file):
                os.remove(processed_file)
            
            return text
            
        except Exception as e:
            print(f"Error transcribing file: {e}")
            return None
    
    def preprocess_audio(self, file_path):
        """
        Preprocess audio file for better recognition
        
        Args:
            file_path (str): Input audio file path
        
        Returns:
            str: Path to preprocessed audio file
        """
        try:
            # Load audio
            audio, sr_orig = librosa.load(file_path, sr=None)
            
            # Resample to 16kHz for better recognition
            if sr_orig != 16000:
                audio = librosa.resample(audio, orig_sr=sr_orig, target_sr=16000)
            
            # Normalize audio
            audio = librosa.util.normalize(audio)
            
            # Remove silence
            audio_trimmed, _ = librosa.effects.trim(audio, top_db=20)
            
            # Apply noise reduction (simple high-pass filter)
            audio_filtered = librosa.effects.preemphasis(audio_trimmed)
            
            # Save processed audio
            processed_file = f"processed_{os.path.basename(file_path)}.wav"
            sf.write(processed_file, audio_filtered, 16000)
            
            return processed_file
            
        except Exception as e:
            print(f"Audio preprocessing failed: {e}")
            return file_path
    
    def analyze_text(self, text):
        """
        Analyze transcribed text for insights
        
        Args:
            text (str): Text to analyze
        
        Returns:
            dict: Analysis results
        """
        analysis = {}
        
        # Basic statistics
        words = text.split()
        sentences = text.split('.')
        
        analysis['Word Count'] = len(words)
        analysis['Sentence Count'] = len([s for s in sentences if s.strip()])
        analysis['Character Count'] = len(text)
        analysis['Average Words per Sentence'] = round(len(words) / max(1, len(sentences) - 1), 2)
        
        if NLTK_AVAILABLE:
            try:
                blob = TextBlob(text)
                
                # Sentiment analysis
                sentiment = blob.sentiment
                analysis['Sentiment Polarity'] = round(sentiment.polarity, 3)
                analysis['Sentiment Subjectivity'] = round(sentiment.subjectivity, 3)
                
                # Language detection
                try:
                    analysis['Detected Language'] = blob.detect_language()
                except:
                    analysis['Detected Language'] = 'Unknown'
                
                # Key phrases (simple noun phrases)
                noun_phrases = list(blob.noun_phrases)[:10]
                analysis['Key Phrases'] = ', '.join(noun_phrases) if noun_phrases else 'None detected'
                
            except Exception as e:
                analysis['NLP Analysis'] = f'Error: {str(e)}'
        else:
            analysis['NLP Analysis'] = 'TextBlob not available'
        
        # Speaking rate estimation (words per minute)
        # This is approximate and would need actual audio duration for accuracy
        estimated_duration = len(words) / 150  # Assume 150 WPM average
        analysis['Estimated Speaking Duration'] = f"{estimated_duration:.1f} minutes"
        
        return analysis
    
    def save_session(self, transcriptions, filename=None):
        """
        Save transcription session to JSON file
        
        Args:
            transcriptions (list): List of transcription results
            filename (str): Output filename
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"session_{timestamp}.json"
        
        session_data = {
            'timestamp': datetime.now().isoformat(),
            'transcriptions': transcriptions,
            'total_items': len(transcriptions)
        }
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, indent=2, ensure_ascii=False)
            print(f"Session saved to {filename}")
        except Exception as e:
            print(f"Error saving session: {e}")
    
    def load_session(self, filename):
        """
        Load transcription session from JSON file
        
        Args:
            filename (str): Input filename
        
        Returns:
            dict: Session data
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading session: {e}")
            return None
    
    def real_time_transcription(self, callback, duration=60):
        """
        Real-time transcription with callback for results
        
        Args:
            callback (function): Function to call with transcription results
            duration (int): Maximum duration in seconds
        """
        print("Starting real-time transcription...")
        
        chunk_duration = 2  # Process 2-second chunks
        start_time = time.time()
        
        while time.time() - start_time < duration:
            try:
                # Record chunk
                audio = self.record_audio_advanced(chunk_duration, use_vad=True)
                
                if audio:
                    # Transcribe chunk
                    text = self.transcribe_with_engine(audio, 'google')
                    
                    if text and text.strip():
                        # Call callback with result
                        callback({
                            'text': text,
                            'timestamp': datetime.now().isoformat(),
                            'confidence': 'N/A'  # Would need engine-specific confidence scores
                        })
                
            except KeyboardInterrupt:
                print("Real-time transcription stopped by user")
                break
            except Exception as e:
                print(f"Real-time transcription error: {e}")
                continue
        
        print("Real-time transcription completed")

def main():
    """Demonstration of advanced features"""
    converter = AdvancedSpeechToTextConverter()
    
    while True:
        print("\n=== Advanced Speech-to-Text Converter ===")
        print("1. Record and transcribe (Google)")
        print("2. Record and transcribe (Whisper)")
        print("3. Transcribe file with preprocessing")
        print("4. Real-time transcription")
        print("5. Analyze existing text")
        print("6. Exit")
        
        choice = input("\nSelect an option (1-6): ").strip()
        
        if choice == '1':
            audio = converter.record_audio_advanced(10, use_vad=True)
            if audio:
                text = converter.transcribe_with_engine(audio, 'google')
                if text:
                    print(f"\nTranscribed text: {text}")
                    analysis = converter.analyze_text(text)
                    print("\nText Analysis:")
                    for key, value in analysis.items():
                        print(f"  {key}: {value}")
        
        elif choice == '2':
            if WHISPER_AVAILABLE:
                audio = converter.record_audio_advanced(10, use_vad=True)
                if audio:
                    text = converter.transcribe_with_engine(audio, 'whisper')
                    if text:
                        print(f"\nTranscribed text: {text}")
            else:
                print("Whisper not available. Install with: pip install openai-whisper")
        
        elif choice == '3':
            file_path = input("Enter audio file path: ").strip()
            if os.path.exists(file_path):
                engine = input("Engine (google/whisper): ").strip() or 'google'
                text = converter.transcribe_file_advanced(file_path, engine)
                if text:
                    print(f"\nTranscribed text: {text}")
                    analysis = converter.analyze_text(text)
                    print("\nText Analysis:")
                    for key, value in analysis.items():
                        print(f"  {key}: {value}")
            else:
                print("File not found!")
        
        elif choice == '4':
            print("Starting real-time transcription for 30 seconds...")
            print("Press Ctrl+C to stop early")
            
            def print_result(result):
                print(f"[{result['timestamp'][:19]}] {result['text']}")
            
            converter.real_time_transcription(print_result, 30)
        
        elif choice == '5':
            text = input("Enter text to analyze: ")
            if text.strip():
                analysis = converter.analyze_text(text)
                print("\nText Analysis:")
                for key, value in analysis.items():
                    print(f"  {key}: {value}")
        
        elif choice == '6':
            print("Goodbye!")
            break
        
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    main()
