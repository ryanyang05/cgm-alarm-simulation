# 低血糖警報的延遲與誤報

「生醫工程概論」期末專題的模擬程式，主題是連續血糖監測（CGM）。血糖快速下降時，感測器讀值會落後，警報也會晚響。我們用模擬比較：根據下降趨勢提早通知，能快幾分鐘，又會多出多少誤報。

所有數據都由電腦模擬產生，沒有使用病人資料，也不能用來推論市售產品的表現或作為醫療判斷。

組員：詹恩維、楊翔允

![種子 1 的模擬結果](four-methods/results/fig3.png)

## 主要結果

| 方法 | 中位延遲 | 誤報次數（200 次） |
|---|---:|---:|
| 原始讀值 | 7 分鐘 | 0 |
| 逐點補償 | −4 分鐘（只計入 11 次） | 200 |
| 趨勢補償 | 0 分鐘 | 143 |
| 趨勢＋連續確認 | 3 分鐘 | 20 |

延遲取自「跌破門檻」的曲線，誤報取自「接近後回升」、全程沒有低於 70 mg/dL 的曲線。負值代表提早。

## 資料夾

| 位置 | 內容 | 對應書面報告 |
|---|---|---|
| [four-methods](four-methods) | 四種警報方法的比較、參數測試、互動網頁 | 圖 2、圖 3、表 9、表 10 |
| [bias-and-cap](bias-and-cap) | 固定偏差與補償上限的測試（詹恩維），[另有說明](bias-and-cap/README.md) | 圖 4 至圖 6、表 11 |

`four-methods` 裡的檔案：

| 檔案 | 用途 |
|---|---|
| 互動模擬.html | 可以調整參數的網頁，也是簡報操作影片裡的畫面 |
| model.js | 從上面的網頁取出模型函式，讓網頁和驗算共用同一份程式 |
| simulate.js | 重算表 9、表 10 和一萬次測試，並核對是否和報告相同 |
| cross-check.js | 用同一個模型重算 `bias-and-cap` 的原始結果，逐筆比對 |
| figures.py | 畫圖 2 和圖 3 |
| results | 上面幾支程式的輸出 |

## 直接看網頁

下載整個專案後，用瀏覽器開啟這三個檔案就能操作，不需要安裝任何東西，也不用連網。

- `four-methods/互動模擬.html`
- `bias-and-cap/固定偏差實驗.html`
- `bias-and-cap/配對實驗.html`

## 重跑結果

需要 Node.js 18 以上和 Python 3.10 以上。

```
python -m pip install -r requirements.txt

cd four-methods
node simulate.js
node cross-check.js
python figures.py

cd ../bias-and-cap
python reproduce.py
python figures.py
```

結果只要和報告或原始資料不同，`simulate.js`、`cross-check.js` 和 `reproduce.py` 就會停下來並顯示錯誤。

畫圖需要繁體中文字型。找不到字型時，請把環境變數 `CGM_FONT` 設成字型檔的完整路徑。

## 模型

- 每分鐘取樣一次，共 80 分鐘。參考血糖從 120 mg/dL 開始，第 20 分鐘起每分鐘下降 2.5 mg/dL，降到 57.5 或 77.5 mg/dL 後停住，第 50 分鐘後以相同速率回升。
- 感測器是一階低通模型，時間常數 τ = 8 分鐘，再加上標準差 σ = 3 mg/dL 的高斯雜訊。
- 趨勢補償用最近七筆讀值做直線迴歸，往前推估 h = 6 分鐘，修正量最多 ±18 mg/dL。
- 連續確認要連續三筆估計值低於 70 mg/dL 才發報。
- 同一個種子會產生同一組雜訊，所以每次重跑的結果都一樣。

## 圖 2 的資料來源

Eichenlaub M et al. Performance of Three Continuous Glucose Monitoring Systems in Adults With Type 1 Diabetes. *J Diabetes Sci Technol.* 2026;20(4):1131–1140. [doi:10.1177/19322968251315459](https://doi.org/10.1177/19322968251315459)

## AI 使用說明

互動模擬網頁和 `bias-and-cap` 的程式由 ChatGPT／Codex 協助撰寫及驗算。網頁配色、`model.js`、`simulate.js`、`cross-check.js`、`figures.py` 和本說明由 Claude 協助撰寫。
