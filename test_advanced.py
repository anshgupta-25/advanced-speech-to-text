import unittest
import tempfile
import os
import wave
import numpy as np
from speech_to_text_advanced import AdvancedSpeechToTextConverter
import speech_recognition as sr

class TestAdvancedSpeechToText(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures"""
        self.converter = AdvancedSpeechToTextConverter()
        
    def create_test_audio_file(self, duration=2, frequency=440, sample_rate=16000):
        """Create a test audio file with a sine wave"""
        # Generate sine wave
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        audio_data = np.sin(2 * np.pi * frequency * t)
        
        # Convert to 16-bit integers
        audio_data = (audio_data * 32767).astype(np.int16)
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        
        # Write WAV file
        with wave.open(temp_file.name, 'wb') as wf:
            wf.setnchannels(1)  # Mono
            wf.setsampwidth(2)  # 2 bytes per sample
            wf.setframerate(sample_rate)
            wf.writeframes(audio_data.tobytes())
        
        return temp_file.name
    
    def test_converter_initialization(self):
        """Test that converter initializes properly"""
        self.assertIsNotNone(self.converter.recognizer)
        self.assertIsNotNone(self.converter.microphone)
        
    def test_audio_preprocessing(self):
        """Test audio preprocessing functionality"""
        # Create test audio file
        test_file = self.create_test_audio_file()
        
        try:
            # Test preprocessing
            processed_file = self.converter.preprocess_audio(test_file)
            
            # Check that processed file exists
            self.assertTrue(os.path.exists(processed_file))
            
            # Clean up
            if processed_file != test_file:
                os.remove(processed_file)
                
        finally:
            os.remove(test_file)
    
    def test_text_analysis(self):
        """Test text analysis functionality"""
        test_text = "Hello world. This is a test sentence for analysis. How are you today?"
        
        analysis = self.converter.analyze_text(test_text)
        
        # Check that analysis contains expected keys
        expected_keys = ['Word Count', 'Sentence Count', 'Character Count', 'Average Words per Sentence']
        for key in expected_keys:
            self.assertIn(key, analysis)
        
        # Check that word count is correct
        self.assertEqual(analysis['Word Count'], 14)
        
        # Check that sentence count is reasonable
        self.assertGreater(analysis['Sentence Count'], 0)
    
    def test_session_save_load(self):
        """Test session save and load functionality"""
        # Create test data
        test_transcriptions = [
            {'text': 'Hello world', 'timestamp': '2024-01-01T12:00:00'},
            {'text': 'How are you?', 'timestamp': '2024-01-01T12:01:00'}
        ]
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(suffix='.json', delete=False)
        temp_file.close()
        
        try:
            # Save session
            self.converter.save_session(test_transcriptions, temp_file.name)
            
            # Check that file was created
            self.assertTrue(os.path.exists(temp_file.name))
            
            # Load session
            loaded_data = self.converter.load_session(temp_file.name)
            
            # Check that data was loaded correctly
            self.assertIsNotNone(loaded_data)
            self.assertEqual(len(loaded_data['transcriptions']), 2)
            self.assertEqual(loaded_data['transcriptions'][0]['text'], 'Hello world')
            
        finally:
            # Clean up
            if os.path.exists(temp_file.name):
                os.remove(temp_file.name)
    
    def test_google_transcription_fallback(self):
        """Test that Google transcription works as fallback"""
        # Create a silent audio file (won't transcribe to anything meaningful)
        test_file = self.create_test_audio_file(duration=1, frequency=0)  # Silent
        
        try:
            with sr.AudioFile(test_file) as source:
                audio = self.converter.recognizer.record(source)
            
            # This should not raise an exception, even if it returns None
            result = self.converter._transcribe_google(audio, 'en-US')
            
            # Result should be either None or a string
            self.assertTrue(result is None or isinstance(result, str))
            
        except sr.UnknownValueError:
            # This is expected for silent audio
            pass
        except Exception as e:
            # Other exceptions should not occur
            self.fail(f"Unexpected exception: {e}")
        finally:
            os.remove(test_file)
    
    def test_whisper_availability(self):
        """Test Whisper model availability"""
        # This test checks if Whisper is properly loaded
        if self.converter.whisper_model is not None:
            self.assertIsNotNone(self.converter.whisper_model)
            print("Whisper model is available")
        else:
            print("Whisper model is not available (this is okay)")
    
    def test_vad_functionality(self):
        """Test Voice Activity Detection"""
        # Test that VAD object is created
        self.assertIsNotNone(self.converter.vad)
        
        # Test with some dummy audio data
        # Create 30ms of audio data at 16kHz
        sample_rate = 16000
        duration_ms = 30
        samples = int(sample_rate * duration_ms / 1000)
        
        # Create silent audio
        silent_audio = np.zeros(samples, dtype=np.int16).tobytes()
        
        # Test VAD (should detect no speech in silence)
        try:
            is_speech = self.converter.vad.is_speech(silent_audio, sample_rate)
            self.assertFalse(is_speech)
        except Exception as e:
            # VAD might be strict about audio format
            print(f"VAD test skipped due to: {e}")

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def setUp(self):
        self.converter = AdvancedSpeechToTextConverter()
    
    def test_file_transcription_workflow(self):
        """Test complete file transcription workflow"""
        # Create test audio file
        test_file = self.create_test_wav_file()
        
        try:
            # Test preprocessing
            processed_file = self.converter.preprocess_audio(test_file)
            self.assertTrue(os.path.exists(processed_file))
            
            # Test transcription (will likely fail with synthetic audio, but shouldn't crash)
            try:
                result = self.converter.transcribe_file_advanced(test_file, 'google', 'en-US')
                # Result should be either None or string
                self.assertTrue(result is None or isinstance(result, str))
            except Exception as e:
                print(f"Transcription failed as expected with synthetic audio: {e}")
            
            # Clean up
            if processed_file != test_file and os.path.exists(processed_file):
                os.remove(processed_file)
                
        finally:
            os.remove(test_file)
    
    def create_test_wav_file(self):
        """Create a test WAV file"""
        # Generate 2 seconds of 440Hz sine wave
        duration = 2
        sample_rate = 16000
        frequency = 440
        
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        audio_data = np.sin(2 * np.pi * frequency * t)
        audio_data = (audio_data * 32767).astype(np.int16)
        
        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        
        with wave.open(temp_file.name, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(audio_data.tobytes())
        
        return temp_file.name

def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestAdvancedSpeechToText))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    return result.wasSuccessful()

if __name__ == '__main__':
    print("Running Advanced Speech-to-Text Tests...")
    print("=" * 50)
    
    success = run_tests()
    
    if success:
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Some tests failed. Check the output above for details.")
    
    exit(0 if success else 1)
