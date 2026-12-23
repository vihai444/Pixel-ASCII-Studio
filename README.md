# Pixel & ASCII Studio

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green.svg)
![FFmpeg](https://img.shields.io/badge/FFmpeg-Audio%2FVideo%20Sync-orange.svg)
![License](https://img.shields.io/badge/License-PolyForm%20Noncommercial%201.0.0-red.svg)


**Pixel & ASCII Studio** は、動画や画像をレトロな「ピクセルアート（ドット絵）」および「アスキーアート（ASCIIアート）」へ自動変換する軽量デスクトップアプリケーションです。  
**Pixel & ASCII Studio** is a lightweight desktop application that automatically converts videos and images into retro **Pixel Art** and **ASCII Art** animations.

---

## 🎯 開発背景と実用性 (Background & Practical Value)

ゲーム開発（2Dドット絵のプロトタイプ制作）や3DCG・映像制作の現場では、通常の映像や3Dレンダー素材をレトロゲーム風に変換するニーズが多くあります。しかし、既存の商用ソフト（Adobe Premiere Pro や After Effects など）では複数のエフェクトを手動で組み合わせる必要があり、ASCIIアートの書き出しには有料プラグインが必要になります。

本ツールは、**「ワンクリックでの自動化」「完全オフライン・無料」「音声の完全同期」** を実現するために開発しました。

### 既存ツールとの比較 (Comparison with Commercial Software)

| 比較項目 (Feature) | Adobe Premiere Pro / After Effects | **Pixel & ASCII Studio (本ツール)** |
| :--- | :--- | :--- |
| **操作の手軽さ (Workflow)** | 調整レイヤーを作成し、3つのエフェクト（モザイク・ポスタリゼーション・時間ポスタリゼーション）を手動設定 | **ワンクリック自動化：** ファイル選択とスライダー調整のみで即座に書き出し |
| **コスト・動作環境 (Cost & Spec)** | 有料サブスクリプション・高スペックPCが必要 | **完全無料・超軽量：** Python環境のみで低スペックPCでも高速動作 |
| **ASCIIアート機能 (ASCII Art)** | 標準機能なし（外部有料プラグインや複雑なエクスプレッションが必要） | **標準搭載：** 自動コントラスト補正付きで `.txt` / `.png` / `.mp4` を同時出力 |

---

## ✨ 主な機能 (Key Features)

1. **ピクセル動画変換 (Pixel Video with Audio Sync):**
   - ドットサイズ（Pixel Size）、階調数（Color Levels）、アニメーションFPS（Anim FPS）を自由に調整可能。
   - 元の動画の音声を保持したまま、実時間ベースのフレーム計算により **音ズレ（Audio/Video Desync）を完全に防止**。
2. **ピクセル画像変換 (Pixel Image):**
   - 静止画（`.jpg`, `.png`）をレトロゲーム風のドット絵に変換し、劣化のないニアレストネイバー法（`INTER_NEAREST`）で鮮明に出力。
3. **アスキーアート生成＆描画アニメーション (ASCII Art & Live Rendering):**
   - 局所コントラスト補正（**CLAHE**）とエッジ強調処理により、暗い部分（黒マスクや影など）のディテールも潰さずに文字化。
   - 出力形式（`.txt` テキスト / `.png` プレビュー画像 / `.mp4` 描画過程アニメーション動画）をチェックボックスで柔軟に選択可能。
4. **4言語リアルタイム切り替え (Multi-language i18n Support):**
   - **日本語 / English / 中文 / Tiếng Việt** をアプリ再起動なしで即座に切り替え可能。
5. **コンテキスト適応型UI (Context-Aware UI):**
   - 選択した変換モードに応じて不要なスライダーを自動的に非表示化し、ウィンドウサイズを最適化。

---

## 🛠 技術スタックと工夫した点 (Tech Stack & Technical Highlights)

- **言語 / UI:** Python, Tkinter（マルチスレッド `threading` 実装により、動画書き出し中のUIフリーズを防止）
- **画像処理:** OpenCV (`cv2`), NumPy
  - `INTER_LINEAR`（縮小）＋ `INTER_NEAREST`（拡大）の組み合わせによるシャープなドット表現。
  - `CLAHE` アルゴリズムとアンシャープマスクによるASCII変換時の視認性向上。
- **映像・音声エンコード:** FFmpeg (`imageio-ffmpeg`)
  - ブラウザやスマートフォンでも再生可能な `H.264 (libx264)` + `AAC` 形式で自動エンコード。

---

## 📁 ディレクトリ構成 (Project Structure)

```text
PixelStudio/
├── main_ui.py            # メインGUI・マルチスレッド制御 (Main UI & Threading)
├── processor.py          # 画像・動画・ASCII変換コアロジック (Core Processing Engine)
├── languages.py          # 4言語対応辞書データ (i18n Localization Dictionary)
├── Run_PixelStudio.bat   # Windows用ワンクリック起動スクリプト (Quick Launcher)
├── requirements.txt      # 依存ライブラリ一覧 (Dependencies)
└── README.md             # プロジェクト説明書 (Documentation)
```

---

## 🚀 セットアップと実行方法 (Installation & Usage)

### 1. 依存ライブラリのインストール (Install Dependencies)
```bash
pip install -r requirements.txt
```

### 2. アプリの起動 (Run the Application)
- **Windowsの場合:** `Run_PixelStudio.bat` をダブルクリックすると、コンソール画面を表示せずに直接アプリが起動します。
- **コマンドラインから起動する場合:**
```bash
python main_ui.py
```

---

## 📸 スクリーンショット / デモ (Screenshots & Demo)
### 1. アプリケーションUI・4言語切り替え (Application UI & Multi-language)
<img width="400" height="400" alt="ui_demo" src="https://github.com/user-attachments/assets/8d3b2702-8307-4e1f-b4f9-1ea0bbfcb223" />
---

### 2. 静止画のピクセルアート変換 (Image to Pixel Art: Before & After)

| 変換前 (Original) | 変換後 (Pixel Art Output) |
| :---: | :---: |
| <img width="400" alt="Pixel_Image_Input" src="https://github.com/user-attachments/assets/629f5448-2b25-48dc-aa21-ee32342b418b" /> | <img width="400" alt="Pixel_Image_Output2" src="https://github.com/user-attachments/assets/e6806a41-e530-4a6c-94d3-200544625d58" /> |


### 3. ピクセル動画変換デモ (Pixel Video Conversion Demo)
> ※サンプル元動画に音声が含まれていないため無音となっていますが、音声付きの動画を入力した場合は元の音声を保持したまま自動同期されます。  
> *(Note: This demo video has no sound because the original sample video is silent. When an input video contains audio, the tool automatically preserves and syncs the original audio track.)*

> https://github.com/user-attachments/assets/5240f91d-755e-4196-93de-6626717870ef
---
### 4. アスキーアート描画アニメーション (ASCII Art Live Rendering Demo)
<img width="400" height="400" alt="ASCII_Art_Output_preview" src="https://github.com/user-attachments/assets/434797ea-198d-4d76-b701-090de3a192ff" />

## 📄 ライセンス (License)

本プロジェクトは **PolyForm Noncommercial License 1.0.0** の下で公開されており、個人利用・学習・採用選考での評価目的に限り無償でご利用いただけます。  
商用利用（再販、有料サービスへの組み込み、企業内での業務利用など）をご希望の場合は、事前に下記までお問い合わせください。

This project is licensed under the **PolyForm Noncommercial License 1.0.0** (free for personal, educational, and portfolio evaluation purposes only).  
For commercial licensing inquiries (resale, integration into commercial products, or business use), please contact: **[vihai60@gmail.com]**


