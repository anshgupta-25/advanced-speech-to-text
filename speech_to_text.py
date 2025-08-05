import speech_recognition as sr
import pyaudio
import wave
import os
from pydub import AudioSegment
from pydub.playback import play

class SpeechToTextConverter:
    def __init__(self):
        """Initialize the speech recognition engine"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        print("Adjusting for ambient noise... Please wait.")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
        print("Ready!")
    
    def record_audio(self, duration=5):
        """
        Record audio from microphone for specified duration
        
        Args:
            duration (int): Recording duration in seconds
        
        Returns:
            audio: Recorded audio data
        """
        try:
            print(f"Recording for {duration} seconds... Speak now!")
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
    
    def transcribe_audio(self, audio, language='en-US'):
        """
        Convert audio to text using Google Speech Recognition
        
        Args:
            audio: Audio data to transcribe
            language (str): Language code for recognition
        
        Returns:
            str: Transcribed text or None if failed
        """
        if audio is None:
            return None
            
        try:
            print("Transcribing audio...")
            text = self.recognizer.recognize_google(audio, language=language)
            return text
        except sr.UnknownValueError:
            print("Could not understand the audio")
            return None
        except sr.RequestError as e:
            print(f"Error with the speech recognition service: {e}")
            return None
    
    def transcribe_audio_file(self, file_path, language='en-US'):
        """
        Transcribe audio from a file
        
        Args:
            file_path (str): Path to audio file
            language (str): Language code for recognition
        
        Returns:
            str: Transcribed text or None if failed
        """
        try:
            # Convert audio file to WAV format if needed
            audio_file = self.convert_to_wav(file_path)
            
            with sr.AudioFile(audio_file) as source:
                audio = self.recognizer.record(source)
            
            text = self.transcribe_audio(audio, language)
            
            # Clean up temporary file if created
            if audio_file != file_path and os.path.exists(audio_file):
                os.remove(audio_file)
            
            return text
        except Exception as e:
            print(f"Error transcribing file: {e}")
            return None
    
    def convert_to_wav(self, file_path):
        """
        Convert audio file to WAV format if needed
        
        Args:
            file_path (str): Path to input audio file
        
        Returns:
            str: Path to WAV file
        """
        if file_path.lower().endswith('.wav'):
            return file_path
        
        try:
            # Get file extension
            file_ext = os.path.splitext(file_path)[1].lower()
            
            # Load audio file
            if file_ext == '.mp3':
                audio = AudioSegment.from_mp3(file_path)
            elif file_ext == '.m4a':
                audio = AudioSegment.from_file(file_path, "m4a")
            elif file_ext == '.flac':
                audio = AudioSegment.from_file(file_path, "flac")
            else:
                audio = AudioSegment.from_file(file_path)
            
            # Create temporary WAV file
            wav_path = os.path.splitext(file_path)[0] + '_temp.wav'
            audio.export(wav_path, format="wav")
            
            return wav_path
        except Exception as e:
            print(f"Error converting audio file: {e}")
            return file_path
    
    def save_transcription(self, text, filename="transcription.txt"):
        """
        Save transcribed text to a file
        
        Args:
            text (str): Text to save
            filename (str): Output filename
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"Transcription saved to {filename}")
        except Exception as e:
            print(f"Error saving transcription: {e}")


def main():
    """Main function to demonstrate the speech-to-text functionality"""
    converter = SpeechToTextConverter()
    
    while True:
        print("\n=== Speech-to-Text Converter ===")
        print("1. Record and transcribe from microphone")
        print("2. Transcribe from audio file")
        print("3. Exit")
        
        choice = input("\nSelect an option (1-3): ").strip()
        
        if choice == '1':
            # Record from microphone
            duration = input("Enter recording duration in seconds (default 5): ").strip()
            try:
                duration = int(duration) if duration else 5
            except ValueError:
                duration = 5
            
            audio = converter.record_audio(duration)
            if audio:
                text = converter.transcribe_audio(audio)
                if text:
                    print(f"\nTranscribed text: {text}")
                    
                    save = input("Save transcription to file? (y/n): ").strip().lower()
                    if save == 'y':
                        filename = input("Enter filename (default: transcription.txt): ").strip()
                        filename = filename if filename else "transcription.txt"
                        converter.save_transcription(text, filename)
        
        elif choice == '2':
            # Transcribe from file
            file_path = input("Enter the path to the audio file: ").strip()
            if os.path.exists(file_path):
                language = input("Enter language code (default: en-US): ").strip()
                language = language if language else 'en-US'
                
                text = converter.transcribe_audio_file(file_path, language)
                if text:
                    print(f"\nTranscribed text: {text}")
                    
                    save = input("Save transcription to file? (y/n): ").strip().lower()
                    if save == 'y':
                        filename = input("Enter filename (default: transcription.txt): ").strip()
                        filename = filename if filename else "transcription.txt"
                        converter.save_transcription(text, filename)
            else:
                print("File not found!")
        
        elif choice == '3':
            print("Goodbye!")
            break
        
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()
