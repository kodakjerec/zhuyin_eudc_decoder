# zhuyin_eudc_decoder
Decoding Windows EUDC for zhuyin input method

# 起源
Windows 造字程式內的EUDC特殊字元, 整理注音規則, 再從big5常用字找出對應字元, 這樣給TTS語音念稿時, 就能唸出來對照

# 如何使用
## 安裝
首先，請確保您的系統已安裝 Python。
接著，安裝必要的 Python 套件 `pypinyin`：
```bash
pip install pypinyin
```

## 執行
將您的 `TCEUDCPH.TBL` 檔案放置於 `decodeEUDC.py` 相同的目錄下。
然後，執行 `decodeEUDC.py` 腳本：
```bash
python decodeEUDC.py
```
此腳本將會處理 `TCEUDCPH.TBL` 檔案，提取 EUDC 的注音資訊，並生成兩個 JSON 檔案：`eudc_zhuyin.json` 和 `zhuyin_big5.json`。

# 檔案解說
*   `decodeEUDC.py`: 這是主要的 Python 腳本，負責讀取 `TCEUDCPH.TBL` 檔案，解碼 EUDC 注音記錄，並生成 `eudc_zhuyin.json` 和 `zhuyin_big5.json` 這兩個對照檔案。
*   `TCEUDCPH.TBL`: 這是輸入檔案，包含 EUDC (End-User Defined Characters，使用者自造字元) 的注音資料，通常來自 Windows 系統的自訂字元集。
*   `eudc_zhuyin.json`: 這個 JSON 檔案儲存了 EUDC 碼 (以十六進位字串格式表示) 到其對應注音符號的映射。每個條目包含 EUDC 碼、原始注音位元組和解碼後的注音文字。
*   `zhuyin_big5.json`: 這個 JSON 檔案提供了注音符號到單一常用 Big5 字元的映射。其主要目的是為給定的注音發音找到一個「替換」字元，特別是對於可能無法被標準 TTS 語音引擎顯示或發音的 EUDC 字元。
*   `hardwords folder`: 此資料夾包含從 JSON 輸出生成的 TypeScript 檔案 (`eudc_zhuyin.ts`, `zhuyin_big5.ts` 和 `replaceHardWords.ts`)。這些檔案旨在整合到 JavaScript/TypeScript 專案中，以便根據注音發音將 EUDC「難字」替換為其對應的 Big5 字元。`replaceHardWords.ts` 函數展示了如何使用這些映射。