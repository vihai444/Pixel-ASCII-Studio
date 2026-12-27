import cv2
import numpy as np
import os
import subprocess
import tempfile
import imageio_ffmpeg

# Đọc/ghi được đường dẫn tiếng Việt, tiếng Nhật
def imread(path, flag=cv2.IMREAD_COLOR):
    return cv2.imdecode(np.fromfile(path, np.uint8), flag)

def imwrite(path, img):
    ok, buf = cv2.imencode(os.path.splitext(path)[1] or ".png", img)
    if not ok:
        raise RuntimeError("Không ghi được ảnh: " + path)
    buf.tofile(path)

class Source:
    """Một ảnh hoặc video. Frame k được đánh số theo FPS hoạt hình."""
    def __init__(self, path, is_video):
        self.path, self.cap, self.pos, self.last = path, None, 0, None
        if is_video:
            self.cap = cv2.VideoCapture(path)
            self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 24.0
            self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            first = self.raw(0)
        else:
            self.fps, self.n = 1.0, 1
            self.last = first = imread(path)
        if first is None:
            raise ValueError("Không đọc được file đầu vào!")
        h, w = first.shape[:2]
        if w > 1920:
            w, h = 1920, round(h * 1920 / w)
        self.size = (w, h)
        c = cv2.resize(first, self.size)
        self.bg = np.median([c[0, 0], c[0, -1], c[-1, 0], c[-1, -1]], axis=0)

    def total(self, anim_fps):
        return max(1, int(np.ceil(self.n * anim_fps / self.fps))) if self.cap else 1

    def raw(self, i):
        if self.cap is None:
            return self.last
        if i == self.pos - 1:
            return self.last
        if i < self.pos or i > self.pos + 60:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            self.pos = i
        while self.pos <= i:
            ok, f = self.cap.read()
            if not ok:
                return None
            self.last, self.pos = f, self.pos + 1
        return self.last

    def frame(self, k, anim_fps):
        f = self.raw(min(self.n - 1, int(k * self.fps / anim_fps)))
        return self.last if f is None else f

def shrink(src, frame, o):
    f = frame if frame.shape[1::-1] == src.size else cv2.resize(frame, src.size, interpolation=cv2.INTER_AREA)
    w, h = src.size
    size = (max(1, w // o["pixel"]), max(1, h // o["pixel"]))
    f = f.astype(np.float32)
    bg = src.bg.astype(np.float32)
    top = int(np.argmax(bg))  # kênh màu trội của nền (nền xanh dương, xanh lá...)
    excess = bg[top] - np.delete(bg, top).max()
    keyed = o["cut"] and excess > 40
    if keyed:
        # Nền có màu: ước lượng mỗi điểm bị trộn bao nhiêu nền (cho vùng nhòe chuyển động)
        others = np.delete(f, top, axis=2).max(axis=2)
        m = 1 - np.clip((f[..., top] - others) / excess, 0, 1)
        lo = min(0.6, o["tol"] / 300)
        m = np.clip((m - lo) / (0.95 - lo), 0, 1)
        fg = np.clip(f - (1 - m[..., None]) * bg, 0, 255)  # đã nhân alpha, khử ám nền
    else:
        d = f - bg
        m = (np.einsum("ijk,ijk->ij", d, d) > o["tol"] ** 2).astype(np.float32) if o["cut"] else np.ones((h, w), np.float32)
        fg = f * m[..., None]
    a = cv2.resize(m, size, interpolation=cv2.INTER_AREA).reshape(size[1], size[0])
    c = cv2.resize(fg, size, interpolation=cv2.INTER_AREA).reshape(size[1], size[0], 3)
    c = c / np.maximum(a, 1e-3)[..., None]
    if keyed:
        a = np.where(a < 0.1, 0, np.where(a > 0.85, 1, np.ceil(a * 4) / 4)).astype(np.float32)
    else:
        a = (a > 0.35).astype(np.float32)
    return c, a

def make_palette(src, o, start, end):
    px = []
    for k in np.unique(np.linspace(start, end, 8).astype(int)):
        c, a = shrink(src, src.frame(k, o["fps"]), o)
        px.append(c[a > 0])
    px = np.clip(np.concatenate(px), 0, 255).astype(np.uint8)
    if not len(px):
        raise ValueError("Tách nền xóa hết hình. Hãy giảm độ lệch nền.")
    data = np.unique(px, axis=0).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    data = data[::max(1, len(data) // 20000)]
    cv2.setRNGSeed(1)
    pal = cv2.kmeans(data.reshape(-1, 1, 3), min(o["colors"], len(data)), None, crit, 3, cv2.KMEANS_PP_CENTERS)[2].reshape(-1, 3)
    # Bảng tra màu 32x32x32: tính một lần, mỗi frame chỉ việc tra
    g = (np.indices((32, 32, 32)).reshape(3, -1).T * 8 + 4).astype(np.float32)
    idx = ((pal ** 2).sum(axis=1) - 2 * g @ pal.T).argmin(axis=1)
    return np.clip(pal, 0, 255).astype(np.uint8)[idx].reshape(32, 32, 32, 3)

def render(src, frame, o, pal):
    """Trả về ảnh BGRA ở độ phân giải ô pixel."""
    c, a = shrink(src, frame, o)
    q = np.clip(c, 0, 255).astype(np.uint8) >> 3
    out = np.dstack([pal[q[..., 0], q[..., 1], q[..., 2]], a * 255]).astype(np.uint8)
    out[a == 0] = 0
    if o["outline"] and o["cut"]:
        out = np.pad(out, ((1, 1), (1, 1), (0, 0)))
        solid = (out[..., 3] > 0).astype(np.uint8)
        edge = cv2.dilate(solid, cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))) - solid
        out[edge > 0] = (24, 16, 20, 255)
        out = out.copy()
    return out

def full_size(src, small, o):
    """Phóng to về khung gốc, tô nền phẳng (cho MP4 / JPG)."""
    if o["outline"] and o["cut"]:
        small = small[1:-1, 1:-1]
    a = small[..., 3:] / 255.0
    rgb = small[..., :3] * a + src.bg * (1 - a)
    return cv2.resize(rgb.astype(np.uint8), src.size, interpolation=cv2.INTER_NEAREST)

def crop_box(frames):
    ys, xs = np.where(np.logical_or.reduce([f[..., 3] > 0 for f in frames]))
    return slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)

# CHẾ ĐỘ 1: Video pixel. start, end tính từ 0, gồm cả frame cuối
def process_video(path, base, o, start, end, mp4, png, sheet, progress=lambda v: None):
    src = Source(path, True)
    fps = o["fps"]
    pal = make_palette(src, o, start, end)
    sprites = []
    if png or sheet:
        for k in range(start, end + 1):
            sprites.append(render(src, src.frame(k, fps), o, pal))
            progress((k - start + 1) / (end - start + 1) * (0.4 if mp4 else 0.9))
    info = []
    if mp4:
        final = base + ".mp4"
        if os.path.abspath(final) == os.path.abspath(path):
            raise ValueError("Tên file xuất trùng với video gốc!")
        w, h = (v - v % 2 for v in src.size)
        with tempfile.TemporaryDirectory() as tmp:
            temp = os.path.join(tmp, "v.mp4")
            out = cv2.VideoWriter(temp, cv2.VideoWriter_fourcc(*"mp4v"), src.fps, (w, h))
            i, step, img = int(np.ceil(start * src.fps / fps)), None, None
            stop = min(src.n, int(np.ceil((end + 1) * src.fps / fps)))
            while i < stop:
                f = src.raw(i)
                if f is None:
                    break
                k = int(i * fps / src.fps)
                if k != step:
                    img, step = full_size(src, render(src, f, o, pal), o)[:h, :w], k
                out.write(img)
                progress((0.4 if sprites else 0) + 0.5 * i / max(1, stop))
                i += 1
            out.release()
            cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", temp,
                   "-ss", str(start / fps), "-t", str((end - start + 1) / fps), "-i", path,
                   "-map", "0:v:0", "-map", "1:a:0?", "-c:v", "libx264", "-crf", "18",
                   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", final]
            r = subprocess.run(cmd, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if r.returncode != 0:
                raise RuntimeError(r.stderr.decode(errors="replace")[-300:])
        info.append(final)
    if sprites:
        if o["cut"]:
            ys, xs = crop_box(sprites)
            sprites = [s[ys, xs] for s in sprites]
        h, w = sprites[0].shape[:2]
        if png:
            folder = base + "_frames"
            os.makedirs(folder, exist_ok=True)
            for n, s in enumerate(sprites):
                imwrite(os.path.join(folder, f"frame_{start + n + 1:04d}.png"), s)
            info.append(f"{folder} ({w}x{h})")
        if sheet:
            cols = int(np.ceil(np.sqrt(len(sprites))))
            rows = -(-len(sprites) // cols)
            canvas = np.zeros((rows * h, cols * w, 4), np.uint8)
            for n, s in enumerate(sprites):
                y, x = (n // cols) * h, (n % cols) * w
                canvas[y:y + h, x:x + w] = s
            imwrite(base + "_sheet.png", canvas)
            warn = " ⚠ > 8192px" if max(canvas.shape[:2]) > 8192 else ""
            info.append(f"{base}_sheet.png ({w}x{h}, {cols} x {rows}){warn}")
    return "\n".join(info)

# CHẾ ĐỘ 2: Ảnh pixel
def process_image(path, final, o):
    src = Source(path, False)
    s = render(src, src.last, o, make_palette(src, o, 0, 0))
    if final.lower().endswith(".png") and o["cut"]:
        ys, xs = crop_box([s])
        imwrite(final, s[ys, xs])
    else:
        imwrite(final, full_size(src, s, o))
    return final

# CHẾ ĐỘ 3: Tranh ký tự. cols = số ký tự mỗi dòng
def ascii_lines(path, cols):
    image = imread(path, 0)
    if image is None:
        raise ValueError("Không đọc được file ảnh!")
    image = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8)).apply(image)
    image = cv2.addWeighted(image, 1.6, cv2.GaussianBlur(image, (0, 0), 2.0), -0.6, 0)
    rows = max(1, min(400, round(cols * image.shape[0] / image.shape[1] * 8 / 14)))
    image = cv2.resize(image, (cols, rows), interpolation=cv2.INTER_AREA)
    charmap = " .:-=+*#%@"
    return ["".join(charmap[int(v) * len(charmap) // 256] for v in row) for row in image]

def draw_ascii(lines):
    canvas = np.zeros((len(lines) * 14 + 30, len(lines[0]) * 8 + 30, 3), np.uint8)
    for r, line in enumerate(lines):
        for c, ch in enumerate(line):
            if ch != " ":
                cv2.putText(canvas, ch, (15 + c * 8, 20 + r * 14), cv2.FONT_HERSHEY_SIMPLEX,
                            0.32, (120, 255, 140), 1, cv2.LINE_AA)
    return canvas

def process_image_to_ascii(image_path, base_output_path, cols, export_txt, export_vid, export_img, progress=lambda v: None):
    lines = ascii_lines(image_path, cols)
    canvas = draw_ascii(lines)
    base = os.path.splitext(base_output_path)[0]
    if export_txt:
        with open(base + ".txt", "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    if export_img:
        imwrite(base + "_preview.png", canvas)
    if export_vid:
        h, w = canvas.shape[:2]
        with tempfile.TemporaryDirectory() as tmp:
            temp = os.path.join(tmp, "a.mp4")
            out = cv2.VideoWriter(temp, cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (w, h))
            for r in range(len(lines)):
                part = canvas.copy()
                part[10 + (r + 1) * 14:] = 0
                out.write(part)
                out.write(part)
                progress(0.8 * (r + 1) / len(lines))
            for _ in range(30):
                out.write(canvas)
            out.release()
            r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", temp, "-c:v", "libx264",
                                "-pix_fmt", "yuv420p", base + "_animation.mp4"],
                               capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if r.returncode != 0:
                raise RuntimeError(r.stderr.decode(errors="replace")[-300:])
