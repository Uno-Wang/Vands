# Vands

釜山 2026/12/15 當日行程與本思西面店醫美資料。

頁面：https://uno-wang.github.io/Vands/

- `index.html`：完整頁面（單一檔案）。預設顯示行程，右上角可切換到醫美資料。
- `trip/trip.json`：行程資料（航班、叫車地址、店家清單、當地美食）。
- `trip/build_trip.py`：把 `trip.json` 寫進 `index.html` 的行程區塊。

更新店家或美食：編輯 `trip/trip.json` 後執行

    python3 trip/build_trip.py trip/trip.json index.html
