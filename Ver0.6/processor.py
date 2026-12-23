import cv2
import numpy as np
import os
import subprocess
import tempfile
import imageio_ffmpeg

# Hàm dùng chung để biến 1 khung hình (ảnh) thành dạng Pixel Art
def apply_pixel_effect(frame, pixel_size, color_levels):
    h, w = frame.shape[:2]
    small = cv2.resize(frame, (max(1, w // pixel_size), max(1, h // pixel_size)), interpolation=cv2.INTER_LINEAR)
    pixel_frame = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

    # Ép kiểu int32 trước khi tính toán để tuyệt đối không bị tràn số uint8
    div = max(1, 256 // max(1, color_levels))
    pixel_int = (pixel_frame.astype(np.int32) // div) * div + (div // 2)
    return np.clip(pixel_int, 0, 255).astype(np.uint8)

# CHẾ ĐỘ 1: Xử lý Video thành Pixel (Có âm thanh)
def process_video_to_pixel(video_path, final_output, pixel_size, color_levels, anim_fps):
    # Lưu file tạm ngay cạnh file đầu ra để tránh lỗi quyền truy cập thư mục
    temp_video = os.path.splitext(final_output)[0] + "_temp_no_audio.mp4"

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError("Không mở được file video đầu vào! Hãy kiểm tra định dạng hoặc đường dẫn.")

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0

    #max_w = 640
    #if w > max_w:
    #   h = int(h * (max_w / w))
    #   w = max_w

    # Nâng giới hạn lên 1920px (Full HD) để giữ nguyên độ phân giải gốc của video
    max_w = 1920
    if w > max_w:
        h = int(h * (max_w / w))
        w = max_w


    w = max(2, w - (w % 2))
    h = max(2, h - (h % 2))

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(temp_video, fourcc, fps, (w, h))
    if not out.isOpened():
        cap.release()
        raise RuntimeError("Không thể khởi tạo bộ ghi video tạm (VideoWriter).")

    frame_count = 0
    last_pixel_frame = None
    last_anim_step = -1

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        current_time = frame_count / fps
        current_anim_step = int(current_time * anim_fps)

        if current_anim_step != last_anim_step or last_pixel_frame is None:
            frame_resized = cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA)
            last_pixel_frame = apply_pixel_effect(frame_resized, pixel_size, color_levels)
            last_anim_step = current_anim_step

        out.write(last_pixel_frame)
        frame_count += 1

    cap.release()
    out.release()

    if not os.path.exists(temp_video) or os.path.getsize(temp_video) == 0:
        raise RuntimeError("Video tạm không được tạo thành công. Kiểm tra lại video đầu vào.")

    # Ghép âm thanh gốc bằng FFmpeg và kiểm tra lỗi nếu có
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe, "-y",
        "-i", temp_video,
        "-i", video_path,
        "-c:v", "libx264",
        "-crf", "18",          # Giữ chất lượng hình ảnh sắc nét (18 = gần như không suy hao)
        "-preset", "fast",     # Tốc độ xuất video nhanh
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",        # Giữ chất lượng âm thanh gốc 192kbps rõ nét
        "-map", "0:v:0",
        "-map", "1:a:0?",
        "-shortest",
        final_output
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if os.path.exists(temp_video):
        os.remove(temp_video)

    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg gặp lỗi khi xuất video:\n{result.stderr[-300:]}")


# CHẾ ĐỘ 2: Xử lý Ảnh tĩnh thành Ảnh Pixel
def process_image_to_pixel(image_path, final_output, pixel_size, color_levels):
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("Không đọc được file ảnh! Tránh dùng đường dẫn có dấu tiếng Việt.")

    h, w = image.shape[:2]
    max_w = 800
    if w > max_w:
        h = int(h * (max_w / w))
        w = max_w
        image = cv2.resize(image, (w, h), interpolation=cv2.INTER_AREA)

    pixel_image = apply_pixel_effect(image, pixel_size, color_levels)
    cv2.imwrite(final_output, pixel_image)

# CHẾ ĐỘ 3: Xử lý Ảnh tĩnh thành Tranh Ký Tự (Xuất linh hoạt theo tùy chọn tích chọn)
def process_image_to_ascii(image_path, base_output_path, pixel_size, export_txt=True, export_vid=True, export_img=True, window_title="Rendering ASCII Art..."):
    image = cv2.imread(image_path, 0)
    if image is None:
        raise ValueError("Không đọc được file ảnh!")

    # 1. Cân bằng sáng & làm sắc nét đường biên
    clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8))
    image = clahe.apply(image)
    blur = cv2.GaussianBlur(image, (0, 0), 2.0)
    image = cv2.addWeighted(image, 1.6, blur, -0.6, 0)

    # 2. Tính kích thước lưới ký tự
    scale_w = max(2, pixel_size)
    scale_h = max(4, pixel_size * 2)
    new_w = max(20, min(100, int(image.shape[1] / scale_w)))
    new_h = max(15, min(60, int(image.shape[0] / scale_h)))
    image = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)

    charmap = " .:-=+*#%@"
    base_name = os.path.splitext(base_output_path)[0]

    txt_out_path = base_name + ".txt"
    video_out_path = base_name + "_animation.mp4"
    image_out_path = base_name + "_preview.png"

    # Chỉ khởi tạo khung vẽ (Canvas) nếu người dùng có tích chọn Video hoặc Ảnh
    need_canvas = export_vid or export_img
    if need_canvas:
        char_w, char_h = 8, 14
        canvas_w = new_w * char_w + 30
        canvas_h = new_h * char_h + 30
        canvas = np.zeros((canvas_h, canvas_w, 3), dtype=np.uint8)

    # Chỉ khởi tạo VideoWriter & cửa sổ xem trước nếu có tích chọn Video
    if export_vid:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        fps = 30.0
        out_video = cv2.VideoWriter(video_out_path, fourcc, fps, (canvas_w, canvas_h))
        frames_per_line = 2
        preview_delay = max(1, int((frames_per_line * 1000 / fps) - 5))

        cv2.namedWindow(window_title, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_title, min(650, canvas_w), min(650, canvas_h))

    lines_list = []

    for row_idx, row in enumerate(image):
        line_str = ""
        if need_canvas:
            y_pos = 20 + row_idx * char_h

        for col_idx, col in enumerate(row):
            c = int(int(col) * len(charmap) / 256)
            ch = charmap[c]
            line_str += ch

            if need_canvas and ch != " ":
                x_pos = 15 + col_idx * char_w
                cv2.putText(
                    canvas, ch, (x_pos, y_pos),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.32, (120, 255, 140), 1, cv2.LINE_AA
                )

        if export_txt:
            lines_list.append(line_str)

        if export_vid:
            for _ in range(frames_per_line):
                out_video.write(canvas)
            cv2.imshow(window_title, canvas)
            cv2.waitKey(preview_delay)

    # 1. Lưu file .txt nếu được tích
    if export_txt:
        with open(txt_out_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines_list) + '\n')

    # 2. Lưu file ảnh .png nếu được tích
    if export_img:
        cv2.imwrite(image_out_path, canvas)

    # 3. Hoàn tất xuất video .mp4 nếu được tích
    if export_vid:
        for _ in range(30):
            out_video.write(canvas)   
        cv2.waitKey(1000)

        out_video.release()
        cv2.destroyAllWindows()

        temp_mp4 = video_out_path + "_temp.mp4"
        os.replace(video_out_path, temp_mp4)
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        cmd = [
            ffmpeg_exe, "-y",
            "-i", temp_mp4,
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            video_out_path
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        if os.path.exists(temp_mp4):
            os.remove(temp_mp4)
