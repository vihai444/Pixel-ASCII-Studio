# Pixel & ASCII Studio v2.3

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green.svg)
![FFmpeg](https://img.shields.io/badge/FFmpeg-Audio%2FVideo%20Sync-orange.svg)
![License](https://img.shields.io/badge/License-PolyForm%20Noncommercial%201.0.0-red.svg)

動画や画像を「ピクセルアート風」や「アスキーアート」に変換するデスクトップアプリです。
A desktop app that converts videos and images into pixel-art style and ASCII art.

## 開発背景 (Background)

ゲーム開発や映像制作で、通常の映像や3Dレンダー素材をレトロゲーム風に変換する作業を手軽にするために制作しました。

## 主な機能 (Features)

- **ピクセル動画**: 音声付きMP4、PNG連番、スプライトシートを出力。出力するフレーム範囲を指定可能
- **ピクセル画像**: 背景除去した透過PNGを出力
- **背景除去と輪郭線**: 単色背景を透過。色付き背景ではブレた部分を半透明に処理。1px輪郭線
- **アスキーアート**: 横40〜300文字。`.txt` / `.png` / 描画アニメーション `.mp4`
- **プレビュー**: 再生・停止、フレームスライダー、処理状況の表示
- **4言語対応**: 日本語 / English / 中文 / Tiếng Việt

## v2.3の改善点 (What's new)

- 色の減らし方を変更（チャンネルごとの階調化 → k-meansによる共通パレット）
- プレビュー画面、背景除去、スプライト出力を追加
- ASCIIアートの縦横比の崩れを修正

## 技術スタック (Tech Stack)

Python / Tkinter（マルチスレッド） / OpenCV / NumPy / FFmpeg (`imageio-ffmpeg`)

## 使い方 (Usage)

```
pip install -r requirements.txt
python main_ui.py
```

Windowsでは `Run_PixelStudio.bat` のダブルクリックでも起動できます。

## 制作について (About this project)

v2.3の実装にはAI（Claude）を活用しました。仕様の決定、見た目の比較、動作確認は自分で行っています。

## 📸 スクリーンショット / デモ (Screenshots & Demo)


### 最新版 v2.3

### 1. アプリケーションUI
- **プレビュー画面**: 再生・停止、フレームスライダー、ウィンドウの拡大と全画面表示 (F11)
- **書き出し範囲の指定**: 開始フレームと終了フレームを設定
- **出力の選択**: MP4 / PNG連番 / スプライトシート
- **背景除去と1px輪郭線**: 除去の強さをスライダーで調整
- **処理状況の表示**: 進行状況のパーセント表示とプログレスバー

<img width="400" height="400" alt="Ver2 3Ui_demo" src="https://github.com/user-attachments/assets/3a2e7da9-004c-45c3-8d03-cacb82319bde" />




---

### 2. 静止画のピクセルアート変換 (Image to Pixel Art: Before & After)

| 変換前 (Original) | 変換後 (Pixel Art Output) |
| :---: | :---: |
| <img width="400" alt="ASCII_Art_Input" src="https://github.com/user-attachments/assets/643cf8d5-de84-4e68-9aee-2b2ea5f47791" /> | <img width="400" alt="Ver2 3Pixel_Image_Output" src="https://github.com/user-attachments/assets/40f4376b-ba13-48dd-b008-8cb4f8f372cf" /> |


### 3. ピクセル動画変換デモ (Pixel Video Conversion Demo)
> ※サンプル元動画に音声が含まれていないため無音となっていますが、音声付きの動画を入力した場合は元の音声を保持したまま自動同期されます。  
> *(Note: This demo video has no sound because the original sample video is silent. When an input video contains audio, the tool automatically preserves and syncs the original audio track.)*

| 変換前 (Original) | 変換後 (Pixel Output) |
| :---: | :---: |
| <video src="https://github.com/user-attachments/assets/9787642f-d041-4f1b-a8fd-6b5a838c20fc" width="400" controls></video> | <video src="https://github.com/user-attachments/assets/90401ac0-8d03-4067-b4c4-515d721625bb" width="400" controls></video> |

---
### 4. アスキーアート描画アニメーション (ASCII Art Live Rendering Demo)

| 変換前 (Original) | 変換後 (Pixel Art Output) |
| :---: | :---: |
| <img width="400" alt="deltaworks-wagasa-636870_1920" src="https://github.com/user-attachments/assets/0e49d58f-2f36-4db6-b16c-9c28c47541cc" /> | <img width="400" alt="Ver2 3ASCII_Art_Output_preview" src="https://github.com/user-attachments/assets/a88ab20a-5ceb-4a25-9fce-1ba3be380b47" /> |





---

<details>
<summary>旧バージョン v1.0 の画像・動画を見る (Previous version)</summary>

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

</details>

---

## 📄 ライセンス (License)

本プロジェクトは PolyForm Noncommercial License 1.0.0 の下で公開しています。非商用目的であれば無償でご利用いただけます。商用利用をご希望の場合は、事前にお問い合わせください。

This project is licensed under the PolyForm Noncommercial License 1.0.0 (free for noncommercial use). Please contact me for commercial licensing.


