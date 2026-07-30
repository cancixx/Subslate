import sys
import os

print("1. Python initialized...")

try:
    import threading
    import time
    from pathlib import Path
    import customtkinter as ctk
    from tkinter import filedialog, messagebox

    from core.logger import setup_logger
    from core.scanner import MovieScanner, SubtitleFile, check_ffmpeg_status, extract_embedded_subtitles
    from core.parser import parse_subtitle
    from core.translator import NLLBTranslator, TranslationError
    from core.writer import save_subtitle
    from core.resume import ResumeManager
    from core.progress import TelemetryTracker
    from core.transcriber import AudioTranscriber
    print("2. All modules loaded successfully...")

except Exception as e:
    import traceback
    print("\nERROR DURING LOADING:")
    traceback.print_exc()
    input("\nPress ENTER to exit...")
    sys.exit(1)

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip_window = None
        self.widget.bind("<Enter>", self.show_tooltip)
        self.widget.bind("<Leave>", self.hide_tooltip)

    def show_tooltip(self, event=None):
        if self.widget.cget("state") == "disabled":
            x = self.widget.winfo_rootx() + 30
            y = self.widget.winfo_rooty() + 35

            self.tooltip_window = tw = ctk.CTkToplevel(self.widget)
            tw.wm_overrideredirect(True)
            tw.wm_geometry(f"+{x}+{y}")
            tw.attributes("-topmost", True)

            label = ctk.CTkLabel(
                tw, text=self.text, fg_color="#2B2B2B", text_color="#FF4D4D",
                corner_radius=6, padx=10, pady=5, font=ctk.CTkFont(size=12, weight="bold")
            )
            label.pack()

    def hide_tooltip(self, event=None):
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None

class SubslateApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("subslate.ai - High Performance AI Subtitle Translator")
        self.geometry("950x800")

        self.logger = setup_logger()
        self.resume_mgr = ResumeManager()
        self.error_count = 0
        self.success_count = 0
        self.is_processing = False
        
        self.build_ui()
        self.start_telemetry_loop()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)

        # Header
        header = ctk.CTkFrame(self)
        header.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        ctk.CTkLabel(header, text="Subslate.ai", font=ctk.CTkFont(size=22, weight="bold")).pack(side="left", padx=15, pady=10)

        # Model Selection
        config_frame = ctk.CTkFrame(self)
        config_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(config_frame, text="Translation Model:").grid(row=0, column=0, padx=10, pady=10)
        self.combo_model = ctk.CTkComboBox(
            config_frame, 
            values=[
                "NLLB-200 600M (Fast - 1.2 GB)", 
                "NLLB-200 1.3B (Balanced - 2.4 GB)", 
                "NLLB-200 3.3B (High Quality - 6.5 GB)"
            ], 
            width=320
        )
        self.combo_model.set("NLLB-200 600M (Fast - 1.2 GB)")
        self.combo_model.grid(row=0, column=1, padx=10, pady=10)

        self.telemetry_var = ctk.BooleanVar(value=False)
        self.sw_telemetry = ctk.CTkSwitch(config_frame, text="Monitor System Resources", variable=self.telemetry_var)
        self.sw_telemetry.grid(row=0, column=2, padx=25, pady=10)

        # Stats Bar
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.grid(row=2, column=0, padx=20, pady=0, sticky="ew")
        
        self.lbl_cpu = ctk.CTkLabel(stats_frame, text="CPU: %0.0", text_color="gray")
        self.lbl_cpu.pack(side="left", padx=10)
        self.lbl_ram = ctk.CTkLabel(stats_frame, text="RAM: %0.0", text_color="gray")
        self.lbl_ram.pack(side="left", padx=10)
        self.lbl_vram = ctk.CTkLabel(stats_frame, text="VRAM: %0.0", text_color="gray")
        self.lbl_vram.pack(side="left", padx=10)
        
        self.lbl_errors = ctk.CTkLabel(stats_frame, text="Errors: 0", text_color="red", font=ctk.CTkFont(weight="bold"))
        self.lbl_errors.pack(side="right", padx=10)
        
        self.lbl_success = ctk.CTkLabel(stats_frame, text="Success: 0", text_color="green", font=ctk.CTkFont(weight="bold"))
        self.lbl_success.pack(side="right", padx=10)

        # Folder Selection & Resume
        folder_frame = ctk.CTkFrame(self)
        folder_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_select = ctk.CTkButton(folder_frame, text="Select Folder & Scan", command=self.select_folder)
        self.btn_select.pack(side="left", padx=15, pady=15)

        self.btn_resume = ctk.CTkButton(
            folder_frame, text="Resume Process", fg_color="#D97706", hover_color="#B45309",
            state="disabled", command=self.resume_pipeline
        )
        self.btn_resume.pack(side="left", padx=10, pady=15)
        self.resume_tooltip = ToolTip(self.btn_resume, "No unfinished process found in this directory")

        self.lbl_folder = ctk.CTkLabel(folder_frame, text="No Folder Selected")
        self.lbl_folder.pack(side="left", padx=10)

        # Languages Options
        opt_frame = ctk.CTkFrame(self)
        opt_frame.grid(row=4, column=0, padx=20, pady=10, sticky="ew")
        
        ctk.CTkLabel(opt_frame, text="Target Language 1:").pack(side="left", padx=10, pady=10)
        self.combo_target1 = ctk.CTkComboBox(opt_frame, values=["None", "Turkish", "English"], width=110)
        self.combo_target1.set("Turkish")
        self.combo_target1.pack(side="left", padx=5)

        ctk.CTkLabel(opt_frame, text="Target Language 2:").pack(side="left", padx=10, pady=10)
        self.combo_target2 = ctk.CTkComboBox(opt_frame, values=["None", "Turkish", "English"], width=110)
        self.combo_target2.set("English")
        self.combo_target2.pack(side="left", padx=5)

        self.btn_start = ctk.CTkButton(opt_frame, text="Start Translation", fg_color="green", command=self.start_pipeline)
        self.btn_start.pack(side="right", padx=15, pady=10)

        # Log Box
        self.textbox_log = ctk.CTkTextbox(self, height=220)
        self.textbox_log.grid(row=5, column=0, padx=20, pady=10, sticky="ew")
        
        self.textbox_log.tag_config("red", foreground="#FF4D4D")
        self.textbox_log.tag_config("orange", foreground="#FFA500")
        self.textbox_log.tag_config("green", foreground="#4CAF50")

        # Progress
        self.lbl_progress = ctk.CTkLabel(self, text="Ready")
        self.lbl_progress.grid(row=6, column=0, sticky="w", padx=20)

        self.progress_bar = ctk.CTkProgressBar(self)
        self.progress_bar.grid(row=7, column=0, padx=20, pady=(10, 5), sticky="ew")
        self.progress_bar.set(0)

        # Signature
        self.lbl_credits = ctk.CTkLabel(
            self, text="Created by Cancixx", 
            font=ctk.CTkFont(size=11, weight="normal"), 
            text_color="#888888"
        )
        self.lbl_credits.grid(row=8, column=0, sticky="e", padx=20, pady=(0, 10))

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.selected_dir = Path(folder)
            self.lbl_folder.configure(text=str(self.selected_dir))
            self.log_message(f"Scanning: {self.selected_dir}")
            
            scanner = MovieScanner(str(self.selected_dir))
            movies = scanner.scan()
            subs_count = sum(len(m.subtitles) for m in movies)
            self.log_message(f"Scan Complete. Found {subs_count} subtitles across {len(movies)} media folders.")

            self.update_resume_button_state()

    def update_resume_button_state(self):
        if hasattr(self, "selected_dir") and self.selected_dir:
            if self.resume_mgr.can_resume(self.selected_dir):
                self.btn_resume.configure(state="normal")
                self.log_message("Unfinished job found in this folder! 'Resume Process' button activated.", level="warning")
            else:
                self.btn_resume.configure(state="disabled")

    def log_message(self, msg: str, level: str = "info"):
        if level == "error":
            self.textbox_log.insert("end", f"> [ERROR] {msg}\n", "red")
        elif level == "warning":
            self.textbox_log.insert("end", f"> [WARNING] {msg}\n", "orange")
        elif level == "success":
            self.textbox_log.insert("end", f"> [SUCCESS] {msg}\n", "green")
        else:
            self.textbox_log.insert("end", f"> {msg}\n")
            
        self.textbox_log.see("end")
        self.logger.info(msg)

    def increment_error(self):
        self.error_count += 1
        self.lbl_errors.configure(text=f"Errors: {self.error_count}")

    def increment_success(self):
        self.success_count += 1
        self.lbl_success.configure(text=f"Success: {self.success_count}")

    def start_telemetry_loop(self):
        def loop():
            while True:
                if self.telemetry_var.get():
                    stats = TelemetryTracker.get_stats()
                    self.lbl_cpu.configure(text=f"CPU: %{stats['cpu']:.1f}", text_color="white")
                    self.lbl_ram.configure(text=f"RAM: %{stats['ram']:.1f}", text_color="white")
                    self.lbl_vram.configure(text=f"VRAM: %{stats['vram']:.1f}", text_color="white")
                else:
                    self.lbl_cpu.configure(text="CPU: Off", text_color="gray")
                    self.lbl_ram.configure(text="RAM: Off", text_color="gray")
                    self.lbl_vram.configure(text="VRAM: Off", text_color="gray")
                time.sleep(2)
        threading.Thread(target=loop, daemon=True).start()

    def get_selected_model_repo(self) -> str:
        model_choice = self.combo_model.get()
        if "1.3B" in model_choice:
            return "entai2965/nllb-200-distilled-1.3B-ctranslate2"
        elif "3.3B" in model_choice:
            return "entai2965/nllb-200-3.3B-ctranslate2"
        else:
            return "entai2965/nllb-200-distilled-600M-ctranslate2"
        
    def get_selected_target_codes(self):
        lang_map = {"Turkish": "tr", "English": "en", "None": None}
        t1 = lang_map.get(self.combo_target1.get())
        t2 = lang_map.get(self.combo_target2.get())
        targets = []
        if t1 and t1 not in targets: targets.append(t1)
        if t2 and t2 not in targets: targets.append(t2)
        return targets

    def start_pipeline(self):
        if not hasattr(self, "selected_dir"):
            messagebox.showwarning("Warning", "Please select a valid folder.")
            return

        targets = self.get_selected_target_codes()
        if not targets:
            messagebox.showwarning("Warning", "Please select at least one valid Target Language (Turkish/English).")
            return

        self.btn_start.configure(state="disabled")
        self.btn_resume.configure(state="disabled")
        self.is_processing = True
        
        self.resume_mgr.start_job(self.selected_dir, targets)
        threading.Thread(target=self.run_process, args=(targets,), daemon=True).start()

    def resume_pipeline(self):
        if not hasattr(self, "selected_dir"): return
        saved_targets = self.resume_mgr.get_saved_targets(self.selected_dir)
        if not saved_targets: saved_targets = self.get_selected_target_codes()

        self.log_message(f"Resuming process... Target Languages: {', '.join([t.upper() for t in saved_targets])}", level="warning")
        self.btn_start.configure(state="disabled")
        self.btn_resume.configure(state="disabled")
        self.is_processing = True
        threading.Thread(target=self.run_process, args=(saved_targets,), daemon=True).start()

    def run_process(self, requested_targets: list):
        try:
            import pysubs2
            from core.language_detector import detect_language
            
            selected_model_repo = self.get_selected_model_repo()
            translator = NLLBTranslator(model_repo=selected_model_repo, log_callback=self.log_message)
            scanner = MovieScanner(str(self.selected_dir))
            movies = scanner.scan()
            
            movies_to_process = [m for m in movies if m.subtitles or m.video]
            total_folders = len(movies_to_process)

            if not movies_to_process:
                self.log_message("Neither video nor subtitle files were found.")
                self.btn_start.configure(state="normal")
                self.update_resume_button_state()
                return

            transcriber = None

            for idx, movie in enumerate(movies_to_process):
                self.lbl_progress.configure(text=f"Processing ({idx+1}/{total_folders}): {movie.folder.name}")
                self.log_message(f"--- Inspecting Folder: {movie.folder.name} ---")

                missing_targets = []
                for t_code in requested_targets:
                    target_file_exists = any(
                        (movie.folder / f"{file.stem}.{t_code}.srt").exists() or 
                        any(s.language == t_code and s.special is None for s in movie.subtitles)
                        for file in [movie.video] if file
                    )
                    if not target_file_exists:
                        missing_targets.append(t_code)

                if not missing_targets:
                    self.log_message(f"SKIPPED (Instant Check: All Target Languages Already Exist): {movie.folder.name}")
                    self.progress_bar.set((idx + 1) / total_folders)
                    continue

                # 1. EMBEDDED SUBTITLE CHECK
                if not movie.subtitles and movie.video:
                    ffmpeg_ok, ffmpeg_msg = check_ffmpeg_status()
                    if ffmpeg_ok:
                        extracted_srts = extract_embedded_subtitles(movie.video)
                        for srt_path in extracted_srts:
                            movie.subtitles.append(SubtitleFile(path=srt_path, language=detect_language(srt_path)))
                    else:
                        self.increment_error()
                        self.log_message(f"FFmpeg NOT WORKING! Reason: {ffmpeg_msg}", level="error")

                # 2. WHISPER AUDIO TRANSCRIPTION
                if not movie.subtitles and movie.video:
                    self.log_message(f"No embedded subtitle found. Transcribing audio via Whisper: {movie.video.name}")
                    if transcriber is None: transcriber = AudioTranscriber(device="cuda")
                    try:
                        generated_srt_path, detected_lang = transcriber.generate_subtitle(movie.video)
                        new_sub = SubtitleFile(path=generated_srt_path, language=detected_lang)
                        movie.subtitles.append(new_sub)
                        self.log_message(f"Whisper subtitle generated ({detected_lang}): {generated_srt_path.name}")
                    except Exception as e:
                        self.increment_error()
                        self.log_message(f"Transcription Error (Whisper): {str(e)}", level="error")
                        self.progress_bar.set((idx + 1) / total_folders)
                        continue

                # 3. NLLB-200 TRANSLATION LOOP
                for target_lang_code in missing_targets:
                    target_name = "Turkish" if target_lang_code == "tr" else "English"

                    source_sub = None
                    for sub in movie.subtitles:
                        if sub.special: continue
                        if sub.language != target_lang_code:
                            source_sub = sub
                            break

                    if not source_sub:
                        self.log_message(f"No suitable source subtitle found (for {target_name}).")
                        continue

                    file_path = source_sub.path
                    
                    if self.resume_mgr.is_file_done(self.selected_dir, file_path):
                        self.log_message(f"Previously translated (Resume Log): {file_path.name}")
                        continue

                    self.log_message(f"TRANSLATING ({source_sub.language.upper()} -> {target_lang_code.upper()}) : {file_path.name}")

                    try:
                        subs = parse_subtitle(file_path)
                        chunk_size = 100
                        lines_buffer, indices_buffer = [], []
                        is_translation_successful = True

                        for sub_idx, item in enumerate(subs):
                            lines_buffer.append(item.text)
                            indices_buffer.append(sub_idx)

                            if len(lines_buffer) >= chunk_size or sub_idx == len(subs) - 1:
                                try:
                                    translated_batch = translator.translate_chunk(
                                        lines_buffer, 
                                        src_lang_code=source_sub.language, 
                                        tgt_lang_code=target_lang_code
                                    )
                                    for buf_idx, trans_text in zip(indices_buffer, translated_batch):
                                        subs[buf_idx].text = trans_text
                                except Exception as te:
                                    self.increment_error()
                                    self.log_message(f"Translation Error ({target_name}): {str(te)}", level="error")
                                    is_translation_successful = False
                                    break
                                
                                lines_buffer.clear()
                                indices_buffer.clear()

                        if is_translation_successful:
                            indicator_text = f"[Translated to {target_name} by Subslate.ai (NLLB-200)]"
                            subs.insert(0, pysubs2.SSAEvent(start=0, end=5000, text=indicator_text))

                            output_dir = str(movie.folder) 
                            saved_path = save_subtitle(subs, file_path, output_dir, target_lang_code)
                            
                            movie.subtitles.append(SubtitleFile(path=saved_path, language=target_lang_code))
                            self.resume_mgr.mark_file_done(self.selected_dir, file_path)
                            self.increment_success()
                            self.log_message(f"SUCCESS -> {saved_path.name}", level="success")
                        else:
                            self.log_message(f"CANCELLED -> {file_path.name} ({target_name} not saved)", level="warning")

                    except Exception as e:
                        self.increment_error()
                        self.log_message(f"FILE PROCESSING ERROR [{file_path.name}]: {str(e)}", level="error")

                self.progress_bar.set((idx + 1) / total_folders)

            self.resume_mgr.mark_completed(self.selected_dir)
            self.log_message("All processes completed successfully.", level="success")
            self.lbl_progress.configure(text="Process Complete")
            self.btn_start.configure(state="normal")
            self.update_resume_button_state()
            self.is_processing = False

        except Exception as e:
            import traceback
            err_msg = traceback.format_exc()
            self.log_message(f"CRITICAL ERROR:\n{err_msg}", level="error")
            self.btn_start.configure(state="normal")
            self.update_resume_button_state()
            self.is_processing = False

if __name__ == "__main__":
    print("3. Launching application window...")
    app = SubslateApp()
    app.mainloop()