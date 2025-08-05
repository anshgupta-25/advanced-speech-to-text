import asyncio
import websockets
import json
import base64
import threading
import queue
from speech_to_text_advanced import AdvancedSpeechToTextConverter
import pyaudio
import wave
import io

class WebSocketTranscriptionServer:
    def __init__(self, host='localhost', port=8765):
        self.host = host
        self.port = port
        self.converter = AdvancedSpeechToTextConverter()
        self.clients = set()
        
    async def register_client(self, websocket):
        """Register a new client"""
        self.clients.add(websocket)
        print(f"Client connected. Total clients: {len(self.clients)}")
        
    async def unregister_client(self, websocket):
        """Unregister a client"""
        self.clients.discard(websocket)
        print(f"Client disconnected. Total clients: {len(self.clients)}")
    
    async def handle_message(self, websocket, message):
        """Handle incoming message from client"""
        try:
            data = json.loads(message)
            action = data.get('action')
            
            if action == 'transcribe_audio':
                # Decode base64 audio data
                audio_data = base64.b64decode(data['audio_data'])
                format = data.get('format', 'wav')
                engine = data.get('engine', 'google')
                language = data.get('language', 'en-US')
                
                # Process audio
                result = await self.process_audio_data(audio_data, format, engine, language)
                
                # Send result back
                response = {
                    'action': 'transcription_result',
                    'text': result,
                    'timestamp': data.get('timestamp'),
                    'client_id': data.get('client_id')
                }
                await websocket.send(json.dumps(response))
                
            elif action == 'ping':
                # Respond to ping
                await websocket.send(json.dumps({'action': 'pong'}))
                
        except Exception as e:
            error_response = {
                'action': 'error',
                'message': str(e)
            }
            await websocket.send(json.dumps(error_response))
    
    async def process_audio_data(self, audio_data, format, engine, language):
        """Process audio data and return transcription"""
        try:
            # Create temporary file
            temp_filename = f"temp_ws_audio.{format}"
            
            with open(temp_filename, 'wb') as f:
                f.write(audio_data)
            
            # Transcribe
            if engine == 'whisper' and self.converter.whisper_model:
                result = self.converter.whisper_model.transcribe(temp_filename)
                text = result["text"].strip()
            else:
                # Use speech_recognition
                import speech_recognition as sr
                r = sr.Recognizer()
                
                with sr.AudioFile(temp_filename) as source:
                    audio = r.record(source)
                
                text = self.converter.transcribe_with_engine(audio, engine, language)
            
            # Clean up
            import os
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
            
            return text or "No speech detected"
            
        except Exception as e:
            return f"Error: {str(e)}"
    
    async def client_handler(self, websocket, path):
        """Handle individual client connection"""
        await self.register_client(websocket)
        try:
            async for message in websocket:
                await self.handle_message(websocket, message)
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            await self.unregister_client(websocket)
    
    def start_server(self):
        """Start the WebSocket server"""
        print(f"Starting WebSocket server on {self.host}:{self.port}")
        start_server = websockets.serve(self.client_handler, self.host, self.port)
        
        loop = asyncio.get_event_loop()
        loop.run_until_complete(start_server)
        print("WebSocket server started!")
        loop.run_forever()

class RealTimeTranscriptionClient:
    def __init__(self, server_url='ws://localhost:8765'):
        self.server_url = server_url
        self.websocket = None
        self.audio_queue = queue.Queue()
        self.is_recording = False
        
    async def connect(self):
        """Connect to WebSocket server"""
        try:
            self.websocket = await websockets.connect(self.server_url)
            print("Connected to transcription server")
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False
    
    async def send_audio(self, audio_data, format='wav', engine='google', language='en-US'):
        """Send audio data to server for transcription"""
        if not self.websocket:
            return None
        
        # Encode audio as base64
        audio_b64 = base64.b64encode(audio_data).decode('utf-8')
        
        message = {
            'action': 'transcribe_audio',
            'audio_data': audio_b64,
            'format': format,
            'engine': engine,
            'language': language,
            'timestamp': str(asyncio.get_event_loop().time()),
            'client_id': 'python_client'
        }
        
        await self.websocket.send(json.dumps(message))
    
    async def listen_for_results(self):
        """Listen for transcription results"""
        if not self.websocket:
            return
        
        try:
            async for message in self.websocket:
                data = json.loads(message)
                if data['action'] == 'transcription_result':
                    print(f"Transcription: {data['text']}")
                elif data['action'] == 'error':
                    print(f"Server error: {data['message']}")
        except websockets.exceptions.ConnectionClosed:
            print("Connection to server lost")
    
    def start_recording(self, duration=30):
        """Start recording audio and sending to server"""
        self.is_recording = True
        
        # Audio settings
        CHUNK = 1024
        FORMAT = pyaudio.paInt16
        CHANNELS = 1
        RATE = 16000
        
        p = pyaudio.PyAudio()
        stream = p.open(format=FORMAT,
                       channels=CHANNELS,
                       rate=RATE,
                       input=True,
                       frames_per_buffer=CHUNK)
        
        print(f"Recording for {duration} seconds...")
        
        frames = []
        for i in range(0, int(RATE / CHUNK * duration)):
            if not self.is_recording:
                break
                
            data = stream.read(CHUNK)
            frames.append(data)
            
            # Send chunks every 2 seconds
            if len(frames) == int(RATE / CHUNK * 2):
                # Convert to WAV
                wav_data = self._frames_to_wav(frames, p, FORMAT, CHANNELS, RATE)
                asyncio.create_task(self.send_audio(wav_data))
                frames = []
        
        # Send remaining frames
        if frames:
            wav_data = self._frames_to_wav(frames, p, FORMAT, CHANNELS, RATE)
            asyncio.create_task(self.send_audio(wav_data))
        
        stream.stop_stream()
        stream.close()
        p.terminate()
        
        print("Recording stopped")
    
    def _frames_to_wav(self, frames, p, format, channels, rate):
        """Convert audio frames to WAV data"""
        wav_buffer = io.BytesIO()
        
        with wave.open(wav_buffer, 'wb') as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(p.get_sample_size(format))
            wf.setframerate(rate)
            wf.writeframes(b''.join(frames))
        
        return wav_buffer.getvalue()
    
    async def disconnect(self):
        """Disconnect from server"""
        if self.websocket:
            await self.websocket.close()
            print("Disconnected from server")

def run_server():
    """Run the WebSocket server"""
    server = WebSocketTranscriptionServer()
    server.start_server()

async def run_client():
    """Run the WebSocket client"""
    client = RealTimeTranscriptionClient()
    
    if await client.connect():
        # Start listening for results in background
        listen_task = asyncio.create_task(client.listen_for_results())
        
        # Start recording
        recording_task = asyncio.create_task(
            asyncio.get_event_loop().run_in_executor(
                None, client.start_recording, 20
            )
        )
        
        # Wait for recording to complete
        await recording_task
        
        # Wait a bit for final results
        await asyncio.sleep(2)
        
        # Disconnect
        await client.disconnect()
        listen_task.cancel()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'server':
        print("Starting WebSocket transcription server...")
        run_server()
    else:
        print("Starting WebSocket transcription client...")
        asyncio.run(run_client())
