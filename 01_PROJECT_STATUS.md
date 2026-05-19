# Week 13 Exercise — 專案狀態

## 專案概述
- **課程**: Remote Sensing and Spatial Information Analysis and Applications
- **主題**: Google Earth Engine & Cloud-Scale Time Series
- **研究區**: 花蓮 — 2024/04/03 地震後與堰塞湖分析
- **AOI BBOX**: [121.2574, 23.6546, 121.4984, 23.7447]

---

## 任務清單

### Phase 1: 環境設置與 GEE 連線
- [x] S1: 環境設定（套件安裝 + GEE 認證 + 中文字型設定）
- [x] S1: AOI 定義與連線測試

### Phase 2: Sentinel-2 光學資料處理
- [ ] S2: ImageCollection 篩選（日期 + 雲量 + 空間範圍）
- [ ] S3: NDVI 計算與 SCL 雲遮罩
- [ ] S4: 月均 NDVI 時間序列（mean/min/max + 空間分布）
- [ ] S4b: 尺度測試（寬幅花蓮 vs 太魯閣聚焦）

### Phase 3: 三期合成比較
- [ ] S5: 三期 NDVI 合成（震前、震後、堰塞湖後）
- [ ] S5 Visual: RGB 真色合成與 ΔNDVI 地圖
- [ ] S5: 損害面積統計

### Phase 4: Sentinel-1 SAR 資料處理
- [ ] S6: SAR GRD 時間序列（VV 極化 + dB 轉換）
- [ ] S7: SAR 震前震後合成 + ΔVV 計算
- [ ] S7: 跨感測器交叉比對（NDVI + SAR 高信心損害）

### Phase 5: 結果匯出
- [ ] S8: GeoTIFF 匯出至 Google Drive

---

## 技術棧
- **雲端平台**: Google Earth Engine (GEE)
- **光學資料**: Sentinel-2 Level-2A Surface Reflectance (Harmonized)
- **SAR 資料**: Sentinel-1 GRD (IW mode, VV polarization)
- **Python 套件**: earthengine-api, geemap, numpy, matplotlib, pandas
- **坐標系統**: EPSG:32651 (UTM Zone 51N)
- **解析度**: Sentinel-2 10m, SAR 10m

---

## 檔案結構
```
week13_exercise/
├── Week13-Student.ipynb          # 學生練習筆記本
├── 01_PROJECT_STATUS.md          # 專案狀態（本檔）
├── 02_ARCHITECTURE.md            # 系統架構
├── 03_TASK_PLAN.md               # 任務執行藍圖
└── 04_SKILL_REGISTRY.md          # 技能註冊表
```

---

## Changelog
- 2026-05-19: 建立 Week 13 Exercise 專案，讀取 Week13-Student.ipynb
