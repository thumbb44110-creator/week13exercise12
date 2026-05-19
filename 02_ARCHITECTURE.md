# Week 13 Exercise — 系統架構

## 系統概述
Week 13 Exercise 使用 Google Earth Engine (GEE) 雲端平台進行大規模衛星時序分析，結合光學（Sentinel-2）與 SAR（Sentinel-1）資料，分析花蓮 2024/04/03 地震後的植被變化與堰塞湖事件。

---

## 核心架構差異

### W8-W12 本地單景分析 vs W13+ 雲端時序分析

| 維度 | W8-W12 本地分析 | W13+ 雲端時序分析 |
|------|----------------|------------------|
| **資料源** | STAC API (Planetary Computer) | GEE Data Catalog |
| **資料範圍** | 單一或多景影像 | 整個影像集（ImageCollection） |
| **處理方式** | 本地下載 → xarray 處理 | 雲端計算 → 結果下載 |
| **時間維度** | 手動選擇時相 | 自動時序篩選與聚合 |
| **空間維度** | 固定 AOI | 動態 AOI 與多尺度分析 |
| **計算規模** | GB 級別 | TB/PB 級別 |
| **運算模式** | Lazy Evaluation（本地） | Server-side（雲端） |

---

## GEE 核心概念

### 1. Lazy Evaluation（惰性求值）
```python
# GEE 不會立即執行，只有呼叫 getInfo() 或 export 時才實際運算
ndvi = image.normalizedDifference(['B8', 'B4'])  # 只建立運算圖譜，不執行
ndvi.getInfo()  # 此時才真正執行並下載結果
```

### 2. ee.Image vs ee.ImageCollection
- **ee.Image**: 單一影像（如單景 Sentinel-2）
- **ee.ImageCollection**: 影像集合（如多年份所有 Sentinel-2）

```python
# 單一影像運算
single_img = ee.Image('COPERNICUS/S2_SR_HARMONIZED/20240401T022631_20240401T023331_T51RQA')

# 影像集合篩選
collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
              .filterDate('2020-01-01', '2026-03-31')
              .filterBounds(aoi)
```

### 3. Reducer（歸約器）
用於將多個值聚合為單一值（如 mean, min, max, median）

```python
# 計算影像集合的中值
median_composite = collection.median()

# 計算空間統計
stats = image.reduceRegion(
    reducer=ee.Reducer.mean().combine(ee.Reducer.min(), sharedInputs=True),
    geometry=aoi,
    scale=100
)
```

---

## 資料流程架構

### 光學資料處理流程
```
GEE Data Catalog
    ↓
Sentinel-2 L2A (Harmonized)
    ↓
filterDate + filterBounds + filterCloud
    ↓
map(mask_and_ndvi)  # 逐影像處理
    ↓
月度聚合 (median reducer)
    ↓
時序統計 (mean/min/max)
    ↓
ΔNDVI 計算 (post - pre)
```

### SAR 資料處理流程
```
GEE Data Catalog
    ↓
Sentinel-1 GRD (IW mode, VV)
    ↓
filterDate + filterBounds + filterOrbit
    ↓
map(get_vv_stats)  # 逐影像提取統計
    ↓
時間序列繪圖
    ↓
震前震後合成 (median)
    ↓
ΔVV 計算
    ↓
跨感測器融合 (NDVI ∩ SAR)
```

---

## 多尺度分析架構

### 三層次空間分析
```
Level 1: Broad Scan (寬幅花蓮 ~240 km²)
    ├── 目標: 區域性異常偵測
    ├── 優點: 涵蓋多種地形（平原、濕地、山地）
    └── 缺點: 訊號稀釋，局部損害不明顯

Level 2: Focused Zoom (太魯閣聚焦 ~1,040 km²)
    ├── 目標: 災害核心區精確分析
    ├── 優點: 訊號強度提升，損害明顯
    └── 缺點: 可能忽略周邊影響

Level 3: Pixel-level Mapping (像素級映射)
    ├── 目標: 個別崩塌疤痕精確定位
    ├── 優點: 最高空間解析度
    └── 缺點: 計算量大，需要後處理
```

---

## 跨感測器融合架構

### ARIA v9.0 多源融合策略
```python
# 高信心損害 = 光學偵測 ∩ SAR 偵測
ndvi_damage = delta_ndvi.lt(-0.15)  # 植被損失
sar_damage = delta_vv.abs().gt(2)   # 後向散射變化
high_confidence = ndvi_damage.And(sar_damage).selfMask()
```

### 融合優勢
- **光學（NDVI）**: 植被健康指標，雲層敏感
- **SAR（VV）**: 表面粗糙度指標，全天候
- **融合**: 互補優勢，提升偵測信心度

---

## 時序分析架構

### 三期事件時間軸
```
Phase 1: 震前基準 (2023/01 - 2024/03)
    ├── 植被正常狀態
    └── SAR 基準後向散射

Phase 2: 震後損害 (2024/04 - 2024/09)
    ├── 地震崩塌導致 NDVI 下降
    ├── 崩塌區 SAR 後向散射變化
    └── 堰塞湖形成

Phase 3: 堰塞湖後 (2025/10 - 2026/03)
    ├── 潰堤後二次損害
    ├── 部分植被恢復
    └── 地形變化穩定
```

---

## 技術關鍵點

### 1. SCL 雲遮罩處理
```python
# Sentinel-2 SCL 分類
good_mask = (scl.eq(4).Or(scl.eq(5)).Or(scl.eq(6)).Or(scl.eq(7)))
# 4=植被, 5=裸土, 6=水體, 7=未分類
```

### 2. NDVI 計算
```python
# NDVI = (NIR - Red) / (NIR + Red)
ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
```

### 3. 空間統計提取
```python
# 三維統計（mean, min, max）
stats = image.reduceRegion(
    reducer=ee.Reducer.mean()
        .combine(ee.Reducer.min(), sharedInputs=True)
        .combine(ee.Reducer.max(), sharedInputs=True),
    geometry=aoi,
    scale=100
)
```

---

## 輸出與匯出

### 雲端計算結果
- **即時視覺化**: geemap.Map 互動地圖
- **統計數據**: getInfo() 下載至本地
- **GeoTIFF 匯出**: export.image.toDrive()

### 本地分析
- **時序繪圖**: matplotlib 時間序列圖
- **統計分析**: pandas 數據框處理
- **後續分類**: 與 W12 分類模型整合

---

## 系統擴展性

### 與 W8-W12 的整合
- **W8**: STAC API 篩選 → GEE ImageCollection 篩選
- **W9**: NDWI 水體偵測 → GEE NDVI 植被偵測
- **W10**: SAR 淹水偵測 → GEE SAR 崩塌偵測
- **W12**: 本地分類 → GEE 雲端分類準備

### 未來擴展方向
- **機器學習整合**: GEE + TensorFlow/PyTorch
- **實時監測**: 自動化時序分析管道
- **多災害整合**: 地震、淹水、土石流綜合監測
