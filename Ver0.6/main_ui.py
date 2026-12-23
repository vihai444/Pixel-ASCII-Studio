import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os

from processor import process_video_to_pixel, process_image_to_pixel, process_image_to_ascii
from languages import TRANSLATIONS

class PixelArtApp:
    def __init__(self, root):
        self.root = root
        self.root.resizable(False, False)

        self.lang_var = tk.StringVar(value="ja")
        self.mode_var = tk.StringVar(value="video")
        self.input_path = tk.StringVar()
        self.status_text = tk.StringVar()

        self.lbl1_text = tk.StringVar()
        self.lbl2_text = tk.StringVar()
        self.lbl3_text = tk.StringVar()

        # Biến lưu trạng thái 3 ô tích chọn của chế độ ASCII (mặc định tích cả 3)
        self.chk_txt_var = tk.BooleanVar(value=True)
        self.chk_vid_var = tk.BooleanVar(value=True)
        self.chk_img_var = tk.BooleanVar(value=True)

        self.create_widgets()
        self.update_language()

    def t(self, key):
        return TRANSLATIONS[self.lang_var.get()][key]

    def create_widgets(self):
        # --- Thanh chọn ngôn ngữ trên cùng ---
        frame_lang = tk.Frame(self.root)
        frame_lang.pack(fill="x", padx=15, pady=(8, 0))

        for code in ["ja", "en", "zh", "vi"]:
            tk.Radiobutton(
                frame_lang, text=TRANSLATIONS[code]["lang_name"],
                variable=self.lang_var, value=code,
                command=self.update_language
            ).pack(side="right", padx=(8, 0))

        # --- Khu vực 1: Chọn chế độ ---
        self.frame_mode = tk.LabelFrame(self.root, padx=10, pady=8)
        self.frame_mode.pack(fill="x", padx=15, pady=5)

        self.rb_video = tk.Radiobutton(
            self.frame_mode, variable=self.mode_var, value="video", command=self.on_mode_change
        )
        self.rb_video.pack(side="left", padx=(0, 12))

        self.rb_image = tk.Radiobutton(
            self.frame_mode, variable=self.mode_var, value="image", command=self.on_mode_change
        )
        self.rb_image.pack(side="left", padx=(0, 12))

        self.rb_ascii = tk.Radiobutton(
            self.frame_mode, variable=self.mode_var, value="ascii", command=self.on_mode_change
        )
        self.rb_ascii.pack(side="left")

        # --- Khu vực 2: Chọn file đầu vào ---
        self.frame_file = tk.LabelFrame(self.root, padx=10, pady=10)
        self.frame_file.pack(fill="x", padx=15, pady=5)

        entry_path = tk.Entry(self.frame_file, textvariable=self.input_path, width=42, state="readonly")
        entry_path.pack(side="left", padx=(0, 8))

        self.btn_browse = tk.Button(self.frame_file, command=self.browse_file)
        self.btn_browse.pack(side="left")

        # --- Khu vực 3: Thanh trượt & Tùy chọn xuất ---
        self.frame_params = tk.LabelFrame(self.root, padx=10, pady=10)
        self.frame_params.pack(fill="x", padx=15, pady=5)

        self.lbl1 = tk.Label(self.frame_params, textvariable=self.lbl1_text, width=25, anchor="w")
        self.lbl1.grid(row=0, column=0, sticky="w")
        self.scale_pixel = tk.Scale(self.frame_params, from_=2, to=32, orient="horizontal", length=200)
        self.scale_pixel.set(8)
        self.scale_pixel.grid(row=0, column=1, padx=8)

        self.lbl2 = tk.Label(self.frame_params, textvariable=self.lbl2_text, width=25, anchor="w")
        self.lbl2.grid(row=1, column=0, sticky="w")
        self.scale_color = tk.Scale(self.frame_params, from_=2, to=32, orient="horizontal", length=200)
        self.scale_color.set(8)
        self.scale_color.grid(row=1, column=1, padx=8)

        self.lbl3 = tk.Label(self.frame_params, textvariable=self.lbl3_text, width=25, anchor="w")
        self.lbl3.grid(row=2, column=0, sticky="w")
        self.scale_fps = tk.Scale(self.frame_params, from_=4, to=24, orient="horizontal", length=200)
        self.scale_fps.set(12)
        self.scale_fps.grid(row=2, column=1, padx=8)

        # Hàng 3: Nhóm 3 Checkbutton cho chế độ ASCII
        self.lbl_opts = tk.Label(self.frame_params, width=25, anchor="w")
        self.lbl_opts.grid(row=3, column=0, sticky="w", pady=(8, 0))

        self.frame_chks = tk.Frame(self.frame_params)
        self.frame_chks.grid(row=3, column=1, sticky="w", padx=8, pady=(8, 0))

        self.chk_txt = tk.Checkbutton(self.frame_chks, variable=self.chk_txt_var)
        self.chk_txt.pack(side="left", padx=(0, 6))

        self.chk_vid = tk.Checkbutton(self.frame_chks, variable=self.chk_vid_var)
        self.chk_vid.pack(side="left", padx=(0, 6))

        self.chk_img = tk.Checkbutton(self.frame_chks, variable=self.chk_img_var)
        self.chk_img.pack(side="left")

        # --- Khu vực 4: Nút xuất file & Trạng thái ---
        self.btn_export = tk.Button(
            self.root, bg="#2b7de9", fg="white",
            font=("Arial", 10, "bold"), height=2, command=self.start_processing
        )
        self.btn_export.pack(fill="x", padx=15, pady=12)

        lbl_status = tk.Label(self.root, textvariable=self.status_text, fg="#333333")
        lbl_status.pack(pady=(0, 15))

    def update_language(self):
        self.root.title(self.t("title"))
        self.frame_mode.config(text=self.t("sec_mode"))
        self.rb_video.config(text=self.t("mode_video"))
        self.rb_image.config(text=self.t("mode_image"))
        self.rb_ascii.config(text=self.t("mode_ascii"))
        self.frame_file.config(text=self.t("sec_file"))
        self.btn_browse.config(text=self.t("btn_browse"))
        self.frame_params.config(text=self.t("sec_params"))
        self.lbl_opts.config(text=self.t("lbl_export_opts"))
        self.chk_txt.config(text=self.t("chk_txt"))
        self.chk_vid.config(text=self.t("chk_vid"))
        self.chk_img.config(text=self.t("chk_img"))
        self.btn_export.config(text=self.t("btn_export"))

        self.refresh_mode_ui(clear_path=False)

    def on_mode_change(self):
        self.refresh_mode_ui(clear_path=True)

    def refresh_mode_ui(self, clear_path=True):
        if clear_path:
            self.input_path.set("")

        mode = self.mode_var.get()
        if mode == "video":
            self.lbl1_text.set(self.t("lbl_pixel"))
            self.lbl2_text.set(self.t("lbl_color"))
            self.lbl3_text.set(self.t("lbl_fps"))
            self.lbl2.grid()
            self.scale_color.grid()
            self.lbl3.grid()
            self.scale_fps.grid()
            self.lbl_opts.grid_remove()
            self.frame_chks.grid_remove()
            if not self.input_path.get():
                self.status_text.set(self.t("status_video"))

        elif mode == "image":
            self.lbl1_text.set(self.t("lbl_pixel"))
            self.lbl2_text.set(self.t("lbl_color"))
            self.lbl2.grid()
            self.scale_color.grid()
            self.lbl3.grid_remove()
            self.scale_fps.grid_remove()
            self.lbl_opts.grid_remove()
            self.frame_chks.grid_remove()
            if not self.input_path.get():
                self.status_text.set(self.t("status_image"))

        elif mode == "ascii":
            self.lbl1_text.set(self.t("lbl_scale"))
            self.lbl2.grid_remove()
            self.scale_color.grid_remove()
            self.lbl3.grid_remove()
            self.scale_fps.grid_remove()
            self.lbl_opts.grid()
            self.frame_chks.grid()
            if not self.input_path.get():
                self.status_text.set(self.t("status_ascii"))

    def browse_file(self):
        mode = self.mode_var.get()
        if mode == "video":
            ftypes = [("Video Files", "*.mp4 *.avi *.mov"), ("All Files", "*.*")]
        else:
            ftypes = [("Image Files", "*.jpg *.jpeg *.png *.bmp"), ("All Files", "*.*")]

        file_selected = filedialog.askopenfilename(filetypes=ftypes)
        if file_selected:
            self.input_path.set(file_selected)
            self.status_text.set(f"{self.t('status_selected')}{os.path.basename(file_selected)}")

    def start_processing(self):
        file_in = self.input_path.get()
        if not file_in:
            messagebox.showwarning(self.t("warn_title"), self.t("warn_msg"))
            return

        mode = self.mode_var.get()

        # Kiểm tra xem ở chế độ ASCII người dùng có tích ít nhất 1 ô không
        if mode == "ascii":
            if not (self.chk_txt_var.get() or self.chk_vid_var.get() or self.chk_img_var.get()):
                messagebox.showwarning(self.t("warn_title"), self.t("warn_no_opt"))
                return

        if mode == "video":
            file_out = filedialog.asksaveasfilename(
                defaultextension=".mp4", filetypes=[("MP4 Video", "*.mp4")],
                initialfile="Pixel_Video_Output.mp4"
            )
        elif mode == "image":
            file_out = filedialog.asksaveasfilename(
                defaultextension=".png", filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg")],
                initialfile="Pixel_Image_Output.png"
            )
        else:
            # Hỏi tên gốc chung (chương trình sẽ tự gắn đuôi .txt / _animation.mp4 / _preview.png)
            file_out = filedialog.asksaveasfilename(
                initialfile="ASCII_Art_Output",
                filetypes=[("Base Name", "*.*")]
            )

        if not file_out:
            return

        p_size = self.scale_pixel.get()
        c_levels = self.scale_color.get()
        a_fps = self.scale_fps.get()
        ascii_opts = (self.chk_txt_var.get(), self.chk_vid_var.get(), self.chk_img_var.get())

        self.btn_export.config(state="disabled")
        self.status_text.set(self.t("status_processing"))

        win_title = self.t("win_preview")
        thread = threading.Thread(
            target=self.run_task,
            args=(mode, file_in, file_out, p_size, c_levels, a_fps, ascii_opts, win_title),
            daemon=True
        )
        thread.start()

    def run_task(self, mode, file_in, file_out, p_size, c_levels, a_fps, ascii_opts, win_title):
        try:
            if mode == "video":
                process_video_to_pixel(file_in, file_out, p_size, c_levels, a_fps)
            elif mode == "image":
                process_image_to_pixel(file_in, file_out, p_size, c_levels)
            elif mode == "ascii":
                exp_txt, exp_vid, exp_img = ascii_opts
                process_image_to_ascii(file_in, file_out, p_size, exp_txt, exp_vid, exp_img, win_title)

            self.root.after(0, lambda: self.on_complete(True, file_out))
        except Exception as e:
            self.root.after(0, lambda: self.on_complete(False, str(e)))

    def on_complete(self, success, message):
        self.btn_export.config(state="normal")
        if success:
            self.status_text.set(self.t("status_done"))
            messagebox.showinfo(self.t("succ_title"), f"{self.t('succ_msg')}{message}")
        else:
            self.status_text.set(self.t("status_error"))
            messagebox.showerror(self.t("err_title"), f"{self.t('err_msg')}{message}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PixelArtApp(root)
    root.mainloop()

