# 資料集類別整合說明

## SMD 與 SPSCD 類別對應關係

參考 SPSCD 分類依據重新安排 SMD 的分類

### SPSCD 原始類別 (Cat. ID 0-11)
- Cat. ID 0: Small Craft
- Cat. ID 1: Small Fishing Boat
- Cat. ID 2: Small Passenger Ship
- Cat. ID 3: Fishing Trawler
- Cat. ID 4: Large Passenger Ship
- Cat. ID 5: Sailing Boat
- Cat. ID 6: Speed Craft
- Cat. ID 7: Motorboat
- Cat. ID 8: Pleasure Yacht
- Cat. ID 9: Medium Ferry
- Cat. ID 10: Large Ferry
- Cat. ID 11: High speed craft

### SMD 原始類別
- Cat. ID 0: Ferry
- Cat. ID 1: Buoy
- Cat. ID 2: Vessel/ship
- Cat. ID 3: Speed boat
- Cat. ID 4: Boat
- Cat. ID 5: Kayak
- Cat. ID 6: Sail boat
- Cat. ID 7: Swimming person
- Cat. ID 8: Flying bird/plane
- Cat. ID 9: Other

## 整合後的新類別映射

### 映射規則（根據圖片）

| SMD Class | SMD Cat. ID | 對應 New Category | New Cat. ID | Description |
|-----------|-------------|-------------------|-------------|-------------|
| Ferry | 0 | Medium Ferry | 9 | 渡輪類別直接對應；SMD中的Ferry普遍較小所以對應Medium Ferry |
| Buoy | 1 | Buoy | 12 | 浮標不是已有類別 |
| Vessel/ship | 2 | Large Passenger Ship | 4 | SMD中這類別涵蓋較多大型船隻，極多目樣式類似Cat. 4及Cat. 10，我們選用Cat. 4 |
| Speed boat | 3 | High speed craft | 11 | 相比Cat. 6的Speed Craft，SMD中的Speed boat較大並類似於Cat. 11 |
| Boat | 4 | Small Fishing Boat | 1 | SMD中的漁船的通用類別，小船較多所以對應 Cat. 1 Small Fishing Boat |
| Kayak | 5 | Small Craft | 0 | 獨木舟屬於小型訓練用船/非機動船隻的範疇 |
| Sail boat | 6 | Sailing Boat | 5 | 帆船類別直接對應 |
| Swimming person | 7 | Swimming person | 13 | 游泳者類別出現極少且不是已有類別 |
| Flying bird/plane | 8 | Flying bird/plane | 14 | 飛禽/飛機不是已有類別 |
| Other | 9 | Other | 15 | 未在原分類中的物件，如海上平台、潛水艇 |

## 最終統一類別列表 (16 個類別)

```
0: Small Craft
1: Small Fishing Boat
2: Small Passenger Ship
3: Fishing Trawler
4: Large Passenger Ship
5: Sailing Boat
6: Speed Craft
7: Motorboat
8: Pleasure Yacht
9: Medium Ferry
10: Large Ferry
11: High Speed Craft
12: Buoy
13: Swimming person
14: Flying bird/plane
15: Other
```

## 使用方式

使用 `remap_smd_categories.py` 腳本來重新映射 SMD 資料集的類別 ID，使其符合新的統一分類系統。
