from pathlib import Path
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import yt_dlp


class VideoDownloaderApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Video Downloader")
        self.root.geometry("620x440")
        self.root.minsize(560, 400)
        self.root.configure(padx=16, pady=16)

        self.output_dir = Path("downloads").resolve()
        self.is_downloading = False

        self._build_ui()

    def _build_ui(self) -> None:
        # Link do vídeo
        ttk.Label(self.root, text="Link do vídeo (Instagram, X/Twitter, YouTube, etc.):").pack(anchor="w")

        url_frame = ttk.Frame(self.root)
        url_frame.pack(fill="x", pady=(4, 12))

        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(url_frame, textvariable=self.url_var)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.paste_btn = ttk.Button(url_frame, text="Colar", command=self._paste_url)
        self.paste_btn.pack(side="right")

        # Pasta de destino
        ttk.Label(self.root, text="Pasta de destino:").pack(anchor="w")

        dir_frame = ttk.Frame(self.root)
        dir_frame.pack(fill="x", pady=(4, 12))

        self.dir_var = tk.StringVar(value=str(self.output_dir))
        self.dir_entry = ttk.Entry(dir_frame, textvariable=self.dir_var, state="readonly")
        self.dir_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.browse_btn = ttk.Button(dir_frame, text="Escolher pasta...", command=self._choose_directory)
        self.browse_btn.pack(side="right")

        # Opções de formato
        options_frame = ttk.Frame(self.root)
        options_frame.pack(fill="x", pady=(0, 12))

        ttk.Label(options_frame, text="Formato:").pack(side="left", padx=(0, 8))
        self.format_var = tk.StringVar(value="video")
        ttk.Radiobutton(options_frame, text="Vídeo (MP4)", variable=self.format_var, value="video").pack(side="left", padx=(0, 12))
        ttk.Radiobutton(options_frame, text="Apenas Áudio (MP3)", variable=self.format_var, value="audio").pack(side="left")

        # Botão de download
        self.download_btn = ttk.Button(self.root, text="Baixar", command=self._start_download)
        self.download_btn.pack(fill="x", pady=(0, 10))

        # Barra de progresso e status
        self.progress = ttk.Progressbar(self.root, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(0, 6))

        self.status_var = tk.StringVar(value="Pronto para baixar.")
        ttk.Label(self.root, textvariable=self.status_var).pack(anchor="w", pady=(0, 8))

        # Log de saída
        ttk.Label(self.root, text="Log:").pack(anchor="w")
        self.log_box = scrolledtext.ScrolledText(self.root, height=10, state="disabled", wrap="word")
        self.log_box.pack(fill="both", expand=True, pady=(4, 0))

    def _paste_url(self) -> None:
        try:
            clipboard_text = self.root.clipboard_get().strip()
            if clipboard_text:
                self.url_var.set(clipboard_text)
        except tk.TclError:
            pass

    def _choose_directory(self) -> None:
        selected = filedialog.askdirectory(initialdir=self.dir_var.get())
        if selected:
            self.output_dir = Path(selected)
            self.dir_var.set(str(self.output_dir))

    def _append_log(self, message: str) -> None:
        def update() -> None:
            self.log_box.configure(state="normal")
            self.log_box.insert("end", message + "\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")

        self.root.after(0, update)

    def _set_status(self, text: str, progress_value: float | None = None) -> None:
        def update() -> None:
            self.status_var.set(text)
            if progress_value is not None:
                self.progress["value"] = progress_value

        self.root.after(0, update)

    def _toggle_controls(self, enabled: bool) -> None:
        def update() -> None:
            state = "normal" if enabled else "disabled"
            self.url_entry.configure(state=state)
            self.paste_btn.configure(state=state)
            self.browse_btn.configure(state=state)
            self.download_btn.configure(state=state)

        self.root.after(0, update)

    def _progress_hook(self, d: dict) -> None:
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            percent = (downloaded / total * 100) if total > 0 else 0.0
            speed = d.get("_speed_str", "").strip()
            eta = d.get("_eta_str", "").strip()
            self._set_status(f"Baixando: {percent:.1f}% | Vel.: {speed} | Restante: {eta}", percent)
        elif status == "finished":
            self._set_status("Download concluído. Processando arquivo...", 100.0)
            self._append_log("Download finalizado. Finalizando pós-processamento...")

    def _start_download(self) -> None:
        if self.is_downloading:
            return

        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Aviso", "Cole ou digite a URL do vídeo antes de baixar.")
            return

        self.output_dir = Path(self.dir_var.get())
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.is_downloading = True
        self._toggle_controls(False)
        self._set_status("Iniciando...", 0.0)
        self._append_log(f"Iniciando download: {url}")

        thread = threading.Thread(target=self._download_worker, args=(url,), daemon=True)
        thread.start()

    def _download_worker(self, url: str) -> None:
        mode = self.format_var.get()

        ydl_opts = {
            "outtmpl": str(self.output_dir / "%(extractor)s - %(title).80s [%(id)s].%(ext)s"),
            "noplaylist": True,
            "progress_hooks": [self._progress_hook],
            "quiet": True,
            "no_warnings": True,
        }

        if mode == "audio":
            ydl_opts.update({
                "format": "bestaudio/best",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            })
        else:
            ydl_opts.update({
                "format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
                "merge_output_format": "mp4",
            })

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get("title", "arquivo")
                self._append_log(f"Concluído: {title}")
                self._set_status("Concluído com sucesso!", 100.0)
                self.root.after(0, lambda: messagebox.showinfo("Sucesso", f"Download concluído:\n{title}"))
        except yt_dlp.utils.DownloadError as exc:
            self._append_log(f"Erro no download: {exc}")
            self._set_status("Erro no download.", 0.0)
            self.root.after(0, lambda: messagebox.showerror("Erro", f"Não foi possível baixar o vídeo:\n{exc}"))
        except Exception as exc:
            self._append_log(f"Erro inesperado: {exc}")
            self._set_status("Erro inesperado.", 0.0)
            self.root.after(0, lambda: messagebox.showerror("Erro", f"Ocorreu um erro inesperado:\n{exc}"))
        finally:
            self.is_downloading = False
            self._toggle_controls(True)


def main() -> None:
    root = tk.Tk()
    VideoDownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
