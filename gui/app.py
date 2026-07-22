import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import pyperclip

# Import modul dari folder lain
from ocr.engine import extract_text
from translator.engine import translate_text
from utils.capture import capture_screen_area

class Home(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SnapTor")
        self.geometry("950x650")
        self.minsize(900, 600)

        self.build_ui()

    def build_ui(self):
        # =====================
        # Header
        # =====================
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))

        title = ctk.CTkLabel(
            header,
            text="SnapTor",
            font=("Segoe UI", 26, "bold")
        )
        title.pack(side="left")

        # Tombol Snap Area (Fitur Manga)
        self.snap_btn = ctk.CTkButton(
            header,
            text="Snap Area",
            width=140,
            height=40,
            fg_color="#2ecc71",
            hover_color="#27ae60",
            font=("Segoe UI", 13, "bold"),
            command=self.handle_snip
        )
        self.snap_btn.pack(side="right", padx=10)

        # =====================
        # Baris Tombol Utama
        # =====================
        button_bar = ctk.CTkFrame(self, fg_color="transparent")
        button_bar.pack(fill="x", padx=20)

        self.upload_btn = ctk.CTkButton(
            button_bar,
            text="Upload Gambar",
            width=180,
            height=40,
            command=self.handle_upload
        )
        self.upload_btn.pack(side="left")

        # =====================
        # Main Content
        # =====================
        content = ctk.CTkFrame(self)
        content.pack(fill="both", expand=True, padx=20, pady=20)

        # --- Kiri: Preview ---
        left = ctk.CTkFrame(content, width=280)
        left.pack(side="left", fill="y", padx=(0, 20), pady=20)

        preview_title = ctk.CTkLabel(
            left,
            text="Preview Gambar",
            font=("Segoe UI", 15, "bold")
        )
        preview_title.pack(anchor="w", padx=15, pady=(15, 10))

        self.preview_container = ctk.CTkFrame(left, width=240, height=320)
        self.preview_container.pack(padx=15, pady=10)
        self.preview_container.pack_propagate(False)

        self.preview_label = None
        self.preview_image = None
        self._reset_preview_label()

        # --- Kanan: OCR & Translate ---
        right = ctk.CTkFrame(content)
        right.pack(side="left", fill="both", expand=True, pady=20)

        # Bagian OCR
        ctk.CTkLabel(right, text="Teks yang Terdeteksi", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(10, 0))
        self.ocr_box = ctk.CTkTextbox(right, height=150)
        self.ocr_box.pack(fill="x", padx=15, pady=5)

        # Bagian Translate
        ctk.CTkLabel(right, text="Hasil Terjemahan", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=15, pady=(15, 0))
        self.translate_box = ctk.CTkTextbox(right, height=150)
        self.translate_box.pack(fill="x", padx=15, pady=5)

        # Tombol Aksi Bawah
        action_frame = ctk.CTkFrame(right, fg_color="transparent")
        action_frame.pack(fill="x", pady=15)

        self.copy_btn = ctk.CTkButton(action_frame, text="Copy Terjemahan", width=140, command=self.handle_copy)
        self.copy_btn.pack(side="left", padx=15)

        self.clear_btn = ctk.CTkButton(action_frame, text="Bersihkan", width=100, fg_color="#e74c3c", hover_color="#c0392b", command=self.handle_clear)
        self.clear_btn.pack(side="left")

        # =====================
        # Status Bar
        # =====================
        self.status_label = ctk.CTkLabel(self, text="Status : Siap", anchor="w")
        self.status_label.pack(fill="x", padx=20, pady=(0, 15))

    # =====================
    # Logika Fungsi
    # =====================

    def _reset_preview_label(self):
        if self.preview_label is not None:
            self.preview_label.destroy()

        self.preview_label = ctk.CTkLabel(self.preview_container, text="Belum ada gambar")
        self.preview_label.place(relx=0.5, rely=0.5, anchor="center")

    def set_preview_image(self, pil_image):
        if pil_image.mode != "RGB":
            pil_image = pil_image.convert("RGB")
        self.preview_image = ctk.CTkImage(light_image=pil_image, size=(220, 300))
        self._reset_preview_label()
        self.preview_label.configure(image=self.preview_image, text="")

    def clear_preview(self):
        self.preview_image = None
        self._reset_preview_label()

    def process_ai(self, image_input):
        """Fungsi pusat untuk memproses gambar ke OCR dan Terjemahan"""
        try:
            self.status_label.configure(text="Status : Menjalankan AI EasyOCR...")
            self.update()

            # 1. OCR
            text_result = extract_text(image_input)
            self.ocr_box.delete("0.0", "end")
            self.ocr_box.insert("0.0", text_result)

            if not text_result.strip():
                self.status_label.configure(text="Status : Tidak ada teks terdeteksi.")
                return

            # 2. Translate
            self.status_label.configure(text="Status : Menerjemahkan...")
            self.update()
            translated = translate_text(text_result, dest_lang='id')
            self.translate_box.delete("0.0", "end")
            self.translate_box.insert("0.0", translated)

            self.status_label.configure(text="Status : Selesai!")
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
            self.status_label.configure(text="Status : Error")

    def handle_upload(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.jpeg *.bmp")])
        if file_path:
            # Tampilkan Preview
            img = Image.open(file_path)
            self.set_preview_image(img)
            
            # Proses AI
            self.process_ai(file_path)

    def handle_snip(self):
        self.snap_btn.configure(state="disabled")
        self.iconify()
        self.update_idletasks()
        self.after(300, self._run_snip)

    def _run_snip(self):
        captured_img, cancel_reason = capture_screen_area(self)

        self.deiconify()
        self.lift()
        self.focus_force()
        self.update()
        self.snap_btn.configure(state="normal")

        if captured_img:
            self.set_preview_image(captured_img)
            self.process_ai(captured_img)
        elif cancel_reason == "too_small":
            self.status_label.configure(
                text="Status : Area terlalu kecil — tarik kotak seleksi lebih besar"
            )
        elif cancel_reason == "escape":
            self.status_label.configure(text="Status : Snip dibatalkan (Esc)")
        else:
            self.status_label.configure(text="Status : Snip dibatalkan")

    def handle_copy(self):
        text = self.translate_box.get("0.0", "end").strip()
        if text:
            pyperclip.copy(text)
            self.status_label.configure(text="Status : Teks berhasil disalin!")

    def handle_clear(self):
        self.ocr_box.delete("0.0", "end")
        self.translate_box.delete("0.0", "end")
        self.clear_preview()
        self.snap_btn.configure(state="normal")
        self.status_label.configure(text="Status : Siap")