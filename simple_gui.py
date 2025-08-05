import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import queue
import time
import os
from speech_to_text_advanced import AdvancedSpeechToTextConverter

class SimpleSpeechToTextGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Speech-to-Text Transcription Tool")
        self.root.geometry("900x600")
        
        # Initialize converter
        self.converter = AdvancedSpeechToTextConverter()
        
        # Threading and queue for non-blocking operations
        self.audio_queue = queue.Queue()
        self.result_queue = queue.Queue()
        self.is_recording = False
        self.recording_thread = None
        
        self.setup_ui()
        self.check_queues()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Advanced Speech-to-Text Converter", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Control Panel
        control_frame = ttk.LabelFrame(main_frame, text="Controls", padding="10")
        control_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        control_frame.columnconfigure(1, weight=1)
        
        # Engine selection
        ttk.Label(control_frame, text="Recognition Engine:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.engine_var = tk.StringVar(value="google")
        engine_combo = ttk.Combobox(control_frame, textvariable=self.engine_var, 
                                   values=["google", "whisper"], state="readonly")
        engine_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # Language selection
        ttk.Label(control_frame, text="Language:").grid(row=0, column=2, sticky=tk.W, padx=(10, 10))
        self.language_var = tk.StringVar(value="en-US")
        language_combo = ttk.Combobox(control_frame, textvariable=self.language_var,
                                     values=["en-US", "en-GB", "es-ES", "fr-FR", "de-DE", "it-IT", "pt-BR", "ja-JP", "ko-KR", "zh-CN"])
        language_combo.grid(row=0, column=3, sticky=(tk.W, tk.E))
        
        # Recording controls
        record_frame = ttk.Frame(control_frame)
        record_frame.grid(row=1, column=0, columnspan=4, pady=(10, 0), sticky=(tk.W, tk.E))
        record_frame.columnconfigure(1, weight=1)
        
        self.record_button = ttk.Button(record_frame, text="Start Recording", command=self.toggle_recording)
        self.record_button.grid(row=0, column=0, padx=(0, 10))
        
        ttk.Label(record_frame, text="Duration (sec):").grid(row=0, column=1, sticky=tk.W, padx=(10, 5))
        self.duration_var = tk.StringVar(value="10")
        duration_spin = ttk.Spinbox(record_frame, from_=1, to=60, textvariable=self.duration_var, width=5)
        duration_spin.grid(row=0, column=2, padx=(0, 10))
        
        file_button = ttk.Button(record_frame, text="Load Audio File", command=self.load_audio_file)
        file_button.grid(row=0, column=3, padx=(10, 0))
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Results area
        results_frame = ttk.LabelFrame(main_frame, text="Transcription Results", padding="10")
        results_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Text area with scrollbar
        self.text_area = scrolledtext.ScrolledText(results_frame, wrap=tk.WORD, width=80, height=15)
        self.text_area.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Buttons frame
        buttons_frame = ttk.Frame(results_frame)
        buttons_frame.grid(row=1, column=0, pady=(10, 0), sticky=(tk.W, tk.E))
        
        ttk.Button(buttons_frame, text="Clear", command=self.clear_text).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Save As...", command=self.save_transcription).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Copy to Clipboard", command=self.copy_to_clipboard).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Analyze Text", command=self.analyze_text).pack(side=tk.LEFT, padx=(0, 5))
        
    def toggle_recording(self):
        """Toggle recording state"""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def start_recording(self):
        """Start audio recording"""
        self.is_recording = True
        self.record_button.config(text="Stop Recording", state="normal")
        self.status_var.set("Recording...")
        self.progress.start()
        
        duration = int(self.duration_var.get())
        engine = self.engine_var.get()
        language = self.language_var.get()
        
        # Start recording in separate thread
        self.recording_thread = threading.Thread(
            target=self._record_audio_thread, 
            args=(duration, engine, language)
        )
        self.recording_thread.start()
    
    def stop_recording(self):
        """Stop audio recording"""
        self.is_recording = False
        self.record_button.config(text="Start Recording")
        self.status_var.set("Processing...")
    
    def _record_audio_thread(self, duration, engine, language):
        """Record audio in separate thread"""
        try:
            # Record audio
            audio_data = self.converter.record_audio_advanced(duration, use_vad=True)
            
            if audio_data and self.is_recording:
                # Transcribe audio
                text = self.converter.transcribe_with_engine(audio_data, engine, language)
                
                # Put result in queue
                self.result_queue.put(('transcription', text))
            else:
                self.result_queue.put(('error', 'Recording failed or was cancelled'))
                
        except Exception as e:
            self.result_queue.put(('error', f'Recording error: {str(e)}'))
        finally:
            self.result_queue.put(('recording_complete', None))
    
    def load_audio_file(self):
        """Load and transcribe audio file"""
        file_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[
                ("Audio files", "*.wav *.mp3 *.m4a *.flac *.ogg"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.status_var.set("Transcribing file...")
            self.progress.start()
            
            engine = self.engine_var.get()
            language = self.language_var.get()
            
            # Process file in separate thread
            thread = threading.Thread(
                target=self._transcribe_file_thread, 
                args=(file_path, engine, language)
            )
            thread.start()
    
    def _transcribe_file_thread(self, file_path, engine, language):
        """Transcribe file in separate thread"""
        try:
            text = self.converter.transcribe_file_advanced(file_path, engine, language)
            self.result_queue.put(('transcription', text))
        except Exception as e:
            self.result_queue.put(('error', f'File transcription error: {str(e)}'))
        finally:
            self.result_queue.put(('processing_complete', None))
    
    def check_queues(self):
        """Check for results from background threads"""
        try:
            while True:
                result_type, data = self.result_queue.get_nowait()
                
                if result_type == 'transcription':
                    if data:
                        timestamp = time.strftime("%H:%M:%S")
                        self.text_area.insert(tk.END, f"[{timestamp}] {data}\n\n")
                        self.text_area.see(tk.END)
                    else:
                        messagebox.showwarning("Warning", "No speech detected or transcription failed")
                
                elif result_type == 'error':
                    messagebox.showerror("Error", data)
                
                elif result_type in ['recording_complete', 'processing_complete']:
                    self.progress.stop()
                    self.status_var.set("Ready")
                    self.is_recording = False
                    self.record_button.config(text="Start Recording")
                
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self.check_queues)
    
    def clear_text(self):
        """Clear transcription text"""
        self.text_area.delete(1.0, tk.END)
    
    def save_transcription(self):
        """Save transcription to file"""
        text = self.text_area.get(1.0, tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "No text to save")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(text)
                messagebox.showinfo("Success", f"Transcription saved to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
    
    def copy_to_clipboard(self):
        """Copy transcription to clipboard"""
        text = self.text_area.get(1.0, tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            messagebox.showinfo("Success", "Text copied to clipboard")
        else:
            messagebox.showwarning("Warning", "No text to copy")
    
    def analyze_text(self):
        """Analyze transcribed text"""
        text = self.text_area.get(1.0, tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "No text to analyze")
            return
        
        # Create analysis window
        analysis_window = tk.Toplevel(self.root)
        analysis_window.title("Text Analysis")
        analysis_window.geometry("600x400")
        
        # Perform analysis
        analysis = self.converter.analyze_text(text)
        
        # Display results
        analysis_text = scrolledtext.ScrolledText(analysis_window, wrap=tk.WORD)
        analysis_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        analysis_text.insert(tk.END, "=== TEXT ANALYSIS ===\n\n")
        for key, value in analysis.items():
            analysis_text.insert(tk.END, f"{key.upper()}: {value}\n")
        
        analysis_text.config(state=tk.DISABLED)

def main():
    """Run the GUI application"""
    root = tk.Tk()
    app = SimpleSpeechToTextGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nApplication terminated by user")

if __name__ == "__main__":
    main()
