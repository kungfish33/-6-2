# 智慧收據記帳系統

## 專案說明
這是一個使用 Python 製作的智慧收據記帳系統，透過 OpenCV 拍攝收據、EasyOCR 進行文字辨識，並使用 SQLite 儲存收據資料。

系統會自動擷取：
- 店家名稱
- 收據日期
- 消費金額
- 自動分類：飲食、交通、娛樂、購物、其他

此外還提供：
- 收據圖片預覽
- 消費紀錄表格
- 本月消費總額顯示
- 圓餅圖與長條圖分析

## 資料夾結構
```
project/
│
├── main.py
├── camera.py
├── ocr.py
├── database.py
├── classifier.py
├── chart.py
├── gui.py
├── README.md
├── receipts/
└── database.db
```

## 安裝套件
請在專案資料夾執行以下指令：

```powershell
cd c:\Users\a0910\Downloads\project
python -m pip install opencv-python easyocr matplotlib pillow
```

如果 `pip` 未安裝於正確環境，請使用 `python -m pip install ...`。

## 執行方式
在專案資料夾執行：

```powershell
python main.py
```

## 操作說明
1. 點擊「拍照」按鈕
2. 在攝影機視窗中按空白鍵拍攝收據
3. 回到 GUI，點擊「OCR辨識」進行收據文字辨識
4. 辨識後即會顯示店家名稱、日期、金額與分類
5. 點擊「消費分析」可顯示本月分類圓餅圖與長條圖

## 錯誤提示
程式中的錯誤會以中文視窗訊息顯示，例如：
- 無法開啟攝影機
- 請先拍照，再進行 OCR 辨識
- OCR失敗
- 本月尚無消費資料，請先加入收據紀錄

## 注意事項
- 若使用筆電或外接攝影機，請先確認攝影機已開啟並授權給程式
- OCR 辨識效果會受收據清晰度與光線影響
- 若收據日期格式為 `YYYY/MM/DD` 或 `YYYY-MM-DD`，程式會自動擷取

## 相機測試網站
若要確認相機是否正常，建議先使用以下網站測試：

- https://webcamtests.com/
- https://www.onlinemictest.com/webcam-test/

只要瀏覽器可成功顯示畫面，程式的拍照功能就應該可以正常運作。
