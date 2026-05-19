# Week 13 Exercise — 技能與工具註冊表

## GEE 核心 API 技能

### ee.ImageCollection 篩選
**技能名稱**: ImageCollection 時空篩選  
**檔案路徑**: Week13-Student.ipynb Cell 4  
**觸發情境**: 需要從 GEE Data Catalog 篩選特定時間範圍與空間範圍的影像集

**程式碼範例**:
```python
s2_col = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
          .filterDate('2020-01-01', '2026-03-31')
          .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 40))
          .filterBounds(aoi))
```

**關鍵參數**:
- `filterDate(start, end)`: 時間範圍篩選
- `filterBounds(geometry)`: 空間範圍篩選
- `ee.Filter.lt(property, value)`: 數值屬性過濾

---

### ee.Image 運算與 NDVI 計算
**技能名稱**: 光譜指數計算（NDVI）  
**檔案路徑**: Week13-Student.ipynb Cell 6  
**觸發情境**: 需要計算植被健康指標或進行光譜分析

**程式碼範例**:
```python
# NDVI = (NIR - Red) / (NIR + Red)
ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
```

**關鍵參數**:
- `normalizedDifference([band1, band2])`: 標準化差分計算
- Sentinel-2 波段: B8=NIR, B4=Red

---

### SCL 雲遮罩處理
**技能名稱**: Sentinel-2 SCL 分層雲層遮罩  
**檔案路徑**: Week13-Student.ipynb Cell 6  
**觸發情境**: 需要移除雲層、雲陰影、雪等干擾像素

**程式碼範例**:
```python
scl = image.select('SCL')
good_mask = (scl.eq(4).Or(scl.eq(5)).Or(scl.eq(6)).Or(scl.eq(7)))
# 4=植被, 5=裸土, 6=水體, 7=未分類
image.updateMask(good_mask)
```

**SCL 分類表**:
| 值 | 類別 | 保留 |
|----|------|------|
| 4 | Vegetation | Yes |
| 5 | Bare soil | Yes |
| 6 | Water | Yes |
| 7 | Unclassified | Yes |
| 3, 8, 9, 10, 11 | Cloud/shadow/snow | No |

---

### ee.Reducer 多維統計
**技能名稱**: 多維度空間統計提取（mean/min/max）  
**檔案路徑**: Week13-Student.ipynb Cell 8  
**觸發情境**: 需要提取影像的空間統計特徵

**程式碼範例**:
```python
stats = image.reduceRegion(
    reducer=ee.Reducer.mean()
        .combine(ee.Reducer.min(), sharedInputs=True)
        .combine(ee.Reducer.max(), sharedInputs=True),
    geometry=aoi,
    scale=100,
    maxPixels=1e8
)
```

**關鍵參數**:
- `combine(sharedInputs=True)`: 鏈結多個 Reducer
- `scale`: 輸出解析度（公尺）
- `maxPixels`: 最大像素數限制

---

### ee.ImageCollection.map()
**技能名稱**: 影像集合逐影像處理  
**檔案路徑**: Week13-Student.ipynb Cell 6  
**觸發情境**: 需要對 ImageCollection 中每張影像應用相同函數

**程式碼範例**:
```python
def mask_and_ndvi(image):
    scl = image.select('SCL')
    good_mask = scl.eq(4).Or(scl.eq(5)).Or(scl.eq(6)).Or(scl.eq(7))
    ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
    return image.addBands(ndvi).updateMask(good_mask)

ndvi_col = s2_col.map(mask_and_ndvi)
```

**關鍵概念**:
- 函數必須接受單一 `ee.Image` 作為輸入
- 函數必須返回單一 `ee.Image`
- GEE 會自動並行化處理

---

### ee.ImageCollection.median()
**技能名稱**: 無雲中值合成  
**檔案路徑**: Week13-Student.ipynb Cell 15  
**觸發情境**: 需要建立多時相影像的代表性合成

**程式碼範例**:
```python
median_composite = collection.select('NDVI').median()
```

**優勢**:
- 中值對異常值（雲層）不敏感
- 適合無雲合成
- 保留時間序列典型特徵

---

## SAR 資料處理技能

### Sentinel-1 GRD 篩選
**技能名稱**: SAR 影像集篩選（IW mode, VV polarization）  
**檔案路徑**: Week13-Student.ipynb Cell 22  
**觸發情境**: 需要篩選特定模式的 SAR 資料

**程式碼範例**:
```python
s1_col = (ee.ImageCollection('COPERNICUS/S1_GRD')
          .filterDate('2022-01-01', '2026-03-31')
          .filter(ee.Filter.eq('instrumentMode', 'IW'))
          .filter(ee.Filter.eq('orbitProperties_pass', 'DESCENDING'))
          .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV'))
          .select('VV'))
```

**關鍵參數**:
- `instrumentMode`: IW (Interferometric Wide swath)
- `orbitProperties_pass`: DESCENDING/ASCENDING（必須一致）
- `transmitterReceiverPolarisation`: VV, VH, HH, HV

---

### SAR 時間序列提取
**技能名稱**: 逐影像統計提取  
**檔案路徑**: Week13-Student.ipynb Cell 23  
**觸發情境**: 需要建立 SAR 時間序列統計

**程式碼範例**:
```python
def get_vv_stats(image):
    stats = image.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=aoi,
        scale=100,
        maxPixels=1e8
    )
    return image.set('mean_VV', stats.get('VV'))

s1_with_stats = s1_col.map(get_vv_stats)
```

---

## 跨感測器融合技能

### 多源條件組合
**技能名稱**: 光學與 SAR 條件交集  
**檔案路徑**: Week13-Student.ipynb Cell 27  
**觸發情境**: 需要建立高信心損害偵測

**程式碼範例**:
```python
ndvi_damage = delta_ndvi.lt(-0.15)  # 植被損失
sar_damage = delta_vv.abs().gt(2)   # SAR 後向散射變化
high_confidence = ndvi_damage.And(sar_damage).selfMask()
```

**融合邏輯**:
- 光學偵測: NDVI < -0.15（植被損失）
- SAR 偵測: |ΔVV| > 2 dB（表面粗糙度變化）
- 高信心: 兩者同時滿足

---

## 視覺化技能

### geemap.Map 互動地圖
**技能名稱**: GEE 資料互動式視覺化  
**檔案路徑**: Week13-Student.ipynb 多個 Cell  
**觸發情境**: 需要視覺化 GEE 計算結果

**程式碼範例**:
```python
Map = geemap.Map(center=[23.70, 121.40], zoom=11)
vis_rgb = {'bands': ['B4', 'B3', 'B2'], 'min': 0, 'max': 3000}
Map.addLayer(image.clip(aoi), vis_rgb, 'Layer Name')
Map.addLayer(aoi, {'color': 'red'}, 'AOI')
Map
```

**視覺化參數**:
- `center`: [lat, lon]
- `zoom`: 縮放級別
- `vis_params`: 波段與數值範圍

---

### matplotlib 時間序列
**技能名稱**: 時序資料繪圖與地震標記  
**檔案路徑**: Week13-Student.ipynb Cell 9  
**觸發情境**: 需要繪製 NDVI 時間序列並標記事件

**程式碼範例**:
```python
fig, ax = plt.subplots(figsize=(14, 5))
ax.plot(dates, values, 'o-', color='green', label='NDVI')
ax.fill_between(dates, min_values, max_values, alpha=0.2, color='green')
ax.axvline(datetime(2024, 4, 3), color='red', linestyle='--', linewidth=2)
ax.set_xlabel('Date')
ax.set_ylabel('NDVI')
ax.legend()
plt.show()
```

---

## 常見錯誤處理

### 錯誤 1: "no project found"
**症狀**: `ee.Initialize()` 失敗  
**原因**: 未指定 Google Cloud Project ID  
**解決**: 
```python
ee.Initialize(project='your-project-id')
```

### 錯誤 2: "User memory limit exceeded"
**症狀**: 計算任務失敗  
**原因**: AOI 太大或解析度太高  
**解決**:
- 減小 AOI
- 增加 `scale` 參數
- 使用 `maxPixels` 限制

### 錯誤 3: "ImageCollection is empty"
**症狀**: 篩選後影像數量為 0  
**原因**: 日期範圍或空間範圍無資料  
**解決**:
- 檢查日期範圍格式
- 驗證 AOI 座標
- 放寬雲量閾值

### 錯誤 4: SAR 軌道不一致
**症狀**: SAR 影像有幾何偽影  
**原因**: 混合升軌與降軌資料  
**解決**:
```python
.filter(ee.Filter.eq('orbitProperties_pass', 'DESCENDING'))
```

---

## GEE 資料集參考

### Sentinel-2 L2A
- **Collection ID**: `COPERNICUS/S2_SR_HARMONIZED`
- **解析度**: 10m (可見光/NIR), 20m (SWIR)
- **重訪周期**: 5 天
- **關鍵波段**: B2=Blue, B3=Green, B4=Red, B8=NIR, SCL=雲層分類

### Sentinel-1 GRD
- **Collection ID**: `COPERNICUS/S1_GRD`
- **模式**: IW (Interferometric Wide swath)
- **極化**: VV, VH, HH, HV
- **重訪周期**: 6-12 天
- **單位**: dB (對數尺度)

### SRTM DEM
- **Image ID**: `USGS/SRTMGL1_003`
- **解析度**: 30m
- **範圍**: 全球
- **用途**: 地形分析、海拔查詢

---

## 匯出技能

### GeoTIFF 匯出至 Google Drive
**技能名稱**: GEE 雲端計算結果本地化  
**檔案路徑**: Week13-Student.ipynb Cell 29  
**觸發情境**: 需要將 GEE 結果匯出供本地分析使用

**程式碼範例**:
```python
task = ee.batch.Export.image.toDrive(
    image=image,
    description='output_filename',
    region=aoi,
    scale=10,
    crs='EPSG:32651',
    maxPixels=1e13
)
task.start()
```

**關鍵參數**:
- `scale`: 輸出解析度（公尺）
- `crs`: 坐標系統（EPSG 代碼）
- `maxPixels`: 最大像素數限制

---

## 環境設定技能

### GEE 認證與初始化
**技能名稱**: GEE 環境設置  
**檔案路徑**: Week13-Student.ipynb Cell 2  
**觸發情境**: 首次使用 GEE 或更換環境

**程式碼範例**:
```python
import ee
ee.Authenticate()  # 首次執行需要瀏覽器授權
ee.Initialize(project='your-project-id')
```

### 跨平台中文字型設定
**技能名稱**: matplotlib 中文字型配置  
**檔案路徑**: Week13-Student.ipynb Cell 2  
**觸發情境**: 需要在圖表中顯示中文

**程式碼範例**:
```python
from matplotlib import font_manager as fm
system = platform.system()
candidates = {
    'Windows': ['Microsoft JhengHei', 'Microsoft YaHei'],
    'Darwin':  ['PingFang TC', 'Heiti TC'],
    'Linux':   ['Noto Sans CJK TC', 'WenQuanYi Micro Hei']
}
# 自動偵測並設定可用字型
```

---

## 技能使用優先級

### 高頻使用（必須熟練）
1. `ee.ImageCollection.filterDate()` + `filterBounds()`
2. `ee.Image.normalizedDifference()` (NDVI)
3. `ee.Reducer.mean()` + `min()` + `max()`
4. `geemap.Map` 視覺化
5. `ee.ImageCollection.map()`

### 中頻使用（重要）
1. SCL 雲遮罩處理
2. `ee.ImageCollection.median()` 合成
3. SAR 影像篩選
4. 跨感測器條件組合
5. matplotlib 時間序列

### 低頻使用（參考）
1. GeoTIFF 匯出
2. 中文字型設定
3. GEE 認證（僅首次）
4. 錯誤處理與除錯
