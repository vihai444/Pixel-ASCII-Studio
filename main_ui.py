import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
from tkinter import ttk
import time
import numpy as np

from processor import Source, make_palette, render, shrink, crop_box, process_video, process_image, process_image_to_ascii, ascii_lines, draw_ascii
import cv2
from languages import TRANSLATIONS

class PixelArtApp:
    def __init__(self, root):
        self.root = root
        self.root.resizable(True, True)
        self.root.bind("<F11>", lambda e: self.root.attributes("-fullscreen", not self.root.attributes("-fullscreen")))
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen", False))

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

        self.src = self.pal = self.job = self.timer = self.art = self.size_key = None
        self.gen = 0
        self.cache, self.sprite_size = {}, "…"
        self.create_widgets()
        self.create_preview()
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

        self.scale_cols = tk.Scale(self.frame_params, from_=40, to=300, orient="horizontal", length=200)
        self.scale_cols.set(120)
        self.scale_cols.grid(row=0, column=1, padx=8)
        self.lbl2 = tk.Label(self.frame_params, textvariable=self.lbl2_text, width=25, anchor="w")
        self.lbl2.grid(row=1, column=0, sticky="w")
        self.scale_color = tk.Scale(self.frame_params, from_=2, to=64, orient="horizontal", length=200)
        self.scale_color.set(8)
        self.scale_color.grid(row=1, column=1, padx=8)

        self.lbl3 = tk.Label(self.frame_params, textvariable=self.lbl3_text, width=25, anchor="w")
        self.lbl3.grid(row=2, column=0, sticky="w")
        self.scale_fps = tk.Scale(self.frame_params, from_=1, to=60, orient="horizontal", length=200)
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

        for w, key in self.i18n:
            w.config(text=self.t(key))
        self.refresh_mode_ui(clear_path=False)
        if self.state_now:
            self.set_state(*self.state_now)
        if self.input_path.get():
            self.status_text.set(self.t("status_selected") + os.path.basename(self.input_path.get()))
        self.update_info()

    def on_mode_change(self):
        self.refresh_mode_ui(clear_path=True)

    def refresh_mode_ui(self, clear_path=True):
        if clear_path:
            self.input_path.set("")
            self.stop()
            self.src = self.art = None
            self.gen += 1
            self.view.config(image="")
            self.info.config(text="")

        mode = self.mode_var.get()
        for w, show in ((self.frame_px, True), (self.frame_range, mode != "image")):
            w.pack(fill="both" if w is self.frame_px else "x", expand=w is self.frame_px) if show else w.pack_forget()
        ascii_mode = mode == "ascii"
        (self.scale_pixel if ascii_mode else self.scale_cols).grid_remove()
        (self.scale_cols if ascii_mode else self.scale_pixel).grid()
        for w in self.pixel_only:
            w.pack_forget()
        if not ascii_mode:
            for w, opt in zip(self.pixel_only, self.pixel_opts):
                w.pack(**opt)
        for w in self.video_only:
            w.pack_forget()
        if mode == "video":
            for w, opt in zip(self.video_only, self.video_opts):
                w.pack(**opt)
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
            self.lbl1_text.set(self.t("lbl_chars"))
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
            self.load_source()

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

        self.stop()
        extra = None
        if mode != "ascii":
            if self.src is None:
                return
            extra = [self.options()]
        if mode == "video":
            try:
                a, b = int(self.start_var.get()), int(self.end_var.get())
            except ValueError:
                a = b = 0
            outs = [v.get() for v in self.outs]
            if not 1 <= a <= b <= self.src.total(extra[0]["fps"]):
                messagebox.showwarning(self.t("warn_title"), self.t("warn_range"))
                return
            if not any(outs):
                messagebox.showwarning(self.t("warn_title"), self.t("warn_no_opt"))
                return
            extra += [a - 1, b - 1, *outs]
            file_out = filedialog.asksaveasfilename(initialfile="Pixel_Video_Output")
            file_out = file_out[:-4] if file_out.lower().endswith(".mp4") else file_out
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

        p_size = self.scale_cols.get()
        c_levels = self.scale_color.get()
        a_fps = self.scale_fps.get()
        ascii_opts = (self.chk_txt_var.get(), self.chk_vid_var.get(), self.chk_img_var.get())

        self.btn_export.config(state="disabled")
        self.status_text.set(self.t("status_processing"))

        win_title = self.t("win_preview")
        thread = threading.Thread(
            target=self.run_task,
            args=(mode, file_in, file_out, p_size, c_levels, a_fps, ascii_opts, win_title, extra),
            daemon=True
        )
        thread.start()

    def run_task(self, mode, file_in, file_out, p_size, c_levels, a_fps, ascii_opts, win_title, extra):
        try:
            if mode == "video":
                file_out = process_video(file_in, file_out, *extra, progress=self.report)
            elif mode == "image":
                process_image(file_in, file_out, *extra)
            elif mode == "ascii":
                exp_txt, exp_vid, exp_img = ascii_opts
                process_image_to_ascii(file_in, file_out, p_size, exp_txt, exp_vid, exp_img, self.report)

            self.root.after(0, lambda: self.on_complete(True, file_out))
        except Exception as e:
            msg = str(e)
            self.root.after(0, lambda: self.on_complete(False, msg))

    def report(self, v):
        def update():
            self.bar.config(value=v * 100)
            self.status_text.set(f"{self.t('status_processing')} {int(v * 100)}%")
        self.root.after(0, update)

    def on_complete(self, success, message):
        self.bar.config(value=100 if success else 0)
        self.btn_export.config(state="normal")
        if success:
            self.status_text.set(self.t("status_done"))
            messagebox.showinfo(self.t("succ_title"), f"{self.t('succ_msg')}{message}")
        else:
            self.status_text.set(self.t("status_error"))
            messagebox.showerror(self.t("err_title"), f"{self.t('err_msg')}{message}")

    # ---------- Xem trước ----------
    def create_preview(self):
        # Đưa các khung cũ sang cột trái, cột phải để xem trước
        old = self.root.pack_slaves()
        left, right = tk.Frame(self.root), tk.Frame(self.root, padx=10, pady=8)
        left.pack(side="left", anchor="n")
        right.pack(side="left", fill="both", expand=True)
        for w in old:
            info = w.pack_info()
            w.pack_forget()
            w.lift(left)
            w.pack(in_=left, fill=info["fill"], padx=info["padx"], pady=info["pady"])
        self.i18n = []

        def add(widget, key):
            self.i18n.append((widget, key))
            return widget

        self.frame_px = tk.Frame(right)
        box = self.box = tk.Frame(self.frame_px, width=480, height=360, bg="#556677")
        box.pack(fill="both", expand=True)
        box.bind("<Configure>", lambda e: self.job or self.show())
        box.pack_propagate(False)
        self.view = tk.Label(box, bg="#556677")
        self.view.pack(expand=True)
        self.info = tk.Label(self.frame_px)
        self.info.pack()
        self.state = tk.Label(self.frame_px, fg="#2b7de9", font=("Arial", 10, "bold"))
        self.state.pack()
        self.state_now = None
        row = cut_row = tk.Frame(self.frame_px)
        row.pack()
        self.cut_var, self.line_var = tk.BooleanVar(value=False), tk.BooleanVar(value=False)
        add(tk.Checkbutton(row, variable=self.cut_var, command=self.reset), "chk_cut").pack(side="left")
        self.chk_line = add(tk.Checkbutton(row, variable=self.line_var, command=self.reset), "chk_line")
        self.chk_line.pack(side="left")
        tol_label = add(tk.Label(self.frame_px), "lbl_tol")
        tol_label.pack()
        self.scale_tol = tk.Scale(self.frame_px, from_=5, to=150, orient="horizontal", length=300)
        self.scale_tol.set(30)
        self.scale_tol.pack()
        self.pixel_only = [cut_row, tol_label, self.scale_tol]
        self.pixel_opts = [{}, {}, {}]
        for sc in (self.scale_cols, self.scale_pixel, self.scale_color, self.scale_fps, self.scale_tol):
            sc.bind("<ButtonRelease-1>", lambda e: self.reset())

        r = self.frame_range = tk.Frame(right)
        self.slider = tk.Scale(r, from_=1, to=1, orient="horizontal", length=460,
                               command=lambda v: self.job or self.show())
        self.slider.pack()
        row = tk.Frame(r)
        row.pack()
        add(tk.Button(row, command=self.play), "btn_play").pack(side="left")
        add(tk.Button(row, command=self.stop), "btn_stop").pack(side="left")
        self.start_var, self.end_var = tk.StringVar(value="1"), tk.StringVar(value="1")
        marks = tk.Frame(row)
        marks.pack(side="left", padx=(12, 0))
        add(tk.Button(marks, command=lambda: self.start_var.set(self.slider.get())), "btn_start").pack(side="left")
        add(tk.Button(marks, command=lambda: self.end_var.set(self.slider.get())), "btn_end").pack(side="left")
        row = range_row = tk.Frame(r)
        row.pack(pady=4)
        add(tk.Label(row), "lbl_from").pack(side="left")
        tk.Entry(row, textvariable=self.start_var, width=7).pack(side="left", padx=4)
        add(tk.Label(row), "lbl_to").pack(side="left")
        tk.Entry(row, textvariable=self.end_var, width=7).pack(side="left", padx=4)
        self.start_var.trace_add("write", self.range_changed)
        self.end_var.trace_add("write", self.range_changed)
        row = out_row = tk.Frame(r)
        row.pack()
        self.video_only = [marks, range_row, out_row]
        self.video_opts = [{"side": "left", "padx": (12, 0)}, {"pady": 4}, {}]
        self.bar = ttk.Progressbar(self.root, maximum=100)
        self.bar.pack(side="bottom", fill="x", before=self.root.pack_slaves()[0])
        self.outs = [tk.BooleanVar(value=v) for v in (True, False, False)]
        for var, key in zip(self.outs, ("out_mp4", "out_png", "out_sheet")):
            add(tk.Checkbutton(row, variable=var), key).pack(side="left")

    def options(self):
        return {"pixel": self.scale_pixel.get(), "colors": self.scale_color.get(),
                "fps": self.scale_fps.get(), "tol": self.scale_tol.get(),
                "cut": self.cut_var.get(), "outline": self.line_var.get()}

    def load_source(self):
        self.stop()
        self.src = self.pal = self.art = self.size_key = None
        self.cache.clear()
        self.sprite_size = "…"
        self.view.config(image="")
        self.slider.set(1)
        if self.mode_var.get() != "ascii":
            try:
                self.src = Source(self.input_path.get(), self.mode_var.get() == "video")
            except Exception as e:
                messagebox.showerror(self.t("err_title"), str(e))
                return
            self.scale_fps.config(from_=1, to=max(1, round(self.src.fps)) if self.src.cap else 60)
            self.fps_used = self.scale_fps.get()
            self.end_var.set(str(self.src.total(self.fps_used)))
            self.start_var.set("1")
        self.reset()

    def sync_state(self):
        on = self.cut_var.get()
        self.chk_line.config(state="normal" if on else "disabled")
        self.scale_tol.config(state="normal" if on else "disabled", fg="black" if on else "#999999")

    def reset(self):
        """Đổi thông số: đợi ngừng chỉnh 300ms rồi mới tính (chạy nền)."""
        self.sync_state()
        if not self.input_path.get():
            return
        if self.src and self.scale_fps.get() != self.fps_used:
            self.scale_fps.config(from_=1, to=max(1, round(self.src.fps)) if self.src.cap else 60)
            self.fps_used = self.scale_fps.get()
            self.end_var.set(str(self.src.total(self.fps_used)))
            self.start_var.set("1")
        if self.timer:
            self.root.after_cancel(self.timer)
        self.set_state("status_processing", 0)
        self.timer = self.root.after(300, self.compute)

    def range_changed(self, *_):
        if self.src and self.mode_var.get() == "video":
            self.reset()

    def compute(self):
        self.timer = None
        self.gen += 1
        gen, path, mode = self.gen, self.input_path.get(), self.mode_var.get()
        o, cols = self.options(), self.scale_cols.get()
        try:
            a, b = int(self.start_var.get()), int(self.end_var.get())
        except ValueError:
            a, b = 1, 1
        if mode != "video":
            a, b = 1, 1

        def post(fn, *args):
            self.root.after(0, lambda: gen == self.gen and fn(*args))

        def work():
            try:
                if mode == "ascii":
                    lines = ascii_lines(path, cols)
                    post(self.set_art, draw_ascii(lines), len(lines), cols)
                    post(self.set_state, "state_ok")
                    return
                src = Source(path, mode == "video")
                n = src.total(o["fps"])
                post(self.set_palette, make_palette(src, o, 0, n - 1), n)
                key = (path, o["pixel"], o["tol"], o["cut"], o["outline"], o["fps"], a, b)
                if key == self.size_key or not 1 <= a <= b <= n:
                    post(self.set_state, "state_ok")
                    return
                post(self.set_size, None, "…")
                union = None
                for k in range(a - 1, b):
                    if gen != self.gen:
                        return
                    alpha = shrink(src, src.frame(k, o["fps"]), o)[1]
                    union = alpha > 0 if union is None else union | (alpha > 0)
                    if (k - a + 1) % 5 == 0:
                        post(self.set_state, "status_processing", (k - a + 2) * 100 // (b - a + 1))
                h, w = union.shape
                if o["cut"] and union.any():
                    ys, xs = np.where(union)
                    pad = 2 if o["outline"] else 0
                    h, w = ys.max() - ys.min() + 1 + pad, xs.max() - xs.min() + 1 + pad
                post(self.set_size, key, f"{w}x{h}")
                post(self.set_state, "state_ok")
            except Exception as e:
                post(self.info.config, {"text": str(e)})
                post(self.set_state, None)
        threading.Thread(target=work, daemon=True).start()

    def set_palette(self, pal, n):
        self.pal = pal
        self.cache.clear()
        self.slider.config(to=n)
        self.show()

    def set_state(self, key, pct=None):
        self.state_now = (key, pct)
        text = self.t(key) if key else ""
        self.state.config(text=text if pct is None else f"{text} {pct}%")
        if pct is not None or key == "state_ok":
            self.bar.config(value=100 if pct is None else pct)

    def set_size(self, key, text):
        self.size_key, self.sprite_size = key, text
        self.update_info()

    def set_art(self, art, rows, cols):
        self.art, self.art_size = art, (cols, rows)
        self.slider.config(to=rows)
        self.start_var.set("1")
        self.end_var.set(str(rows))
        self.slider.set(rows)
        self.show()

    def show(self):
        ascii_mode, k = self.mode_var.get() == "ascii", self.slider.get()
        if ascii_mode:
            if self.art is None:
                return
            s = self.art.copy()
            s[10 + k * 14:] = 0
        else:
            if self.src is None or self.pal is None:
                return
            s = self.cache.get(k)
            if s is None:
                o = self.options()
                s = render(self.src, self.src.frame(k - 1, o["fps"]), o, self.pal)
                if len(self.cache) < 600:
                    self.cache[k] = s
        h, w = s.shape[:2]
        bw, bh = self.box.winfo_width(), self.box.winfo_height()
        if bw < 50:
            bw, bh = 480, 360
        z = min(bw / w, bh / h)
        big = cv2.resize(s, (max(1, int(w * z)), max(1, int(h * z))),
                         interpolation=cv2.INTER_AREA if ascii_mode else cv2.INTER_NEAREST)
        rgb = big[..., :3].copy()
        if not ascii_mode:
            a = big[..., 3:] / 255.0
            rgb = (rgb * a + np.array((119, 102, 85)) * (1 - a)).astype(np.uint8)
        self.photo = tk.PhotoImage(data=cv2.imencode(".ppm", rgb)[1].tobytes(), format="PPM")
        self.view.config(image=self.photo)
        self.update_info()

    def update_info(self):
        if self.mode_var.get() == "ascii":
            if self.art is not None:
                self.info.config(text=self.t("info_ascii").format(w=self.art_size[0], h=self.art_size[1]))
        elif self.src:
            self.info.config(text=self.t("info").format(
                k=self.slider.get(), n=self.src.total(self.scale_fps.get()), s=self.sprite_size,
                w=self.src.size[0], v=self.src.size[1]))

    def play(self):
        if (self.src is None and self.art is None) or self.job:
            return
        def tick():
            began = time.perf_counter()
            try:
                a, b = int(self.start_var.get()), int(self.end_var.get())
            except ValueError:
                a, b = 1, int(self.slider.cget("to"))
            k = self.slider.get() + 1
            self.slider.set(k if a <= k <= b else a)
            self.show()
            self.root.update_idletasks()  # vẽ xong rồi mới hẹn frame tiếp theo
            if self.job:
                spent = int((time.perf_counter() - began) * 1000)
                self.job = self.root.after(max(15, 1000 // self.scale_fps.get() - spent), tick)
        self.job = self.root.after(1, tick)

    def stop(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None

if __name__ == "__main__":
    root = tk.Tk()
    app = PixelArtApp(root)
    root.mainloop()

