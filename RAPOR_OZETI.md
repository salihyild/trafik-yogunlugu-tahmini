# 23. Trafik Yoğunluğu Tahmini — Özet Sonuç Raporu
**Öğrenci:** Salih Yıldırım — 363425021

## 1. Proje Amacı
Saat dilimi, haftanın günü, tatil durumu, hava koşulları ve kavşak verilerini kullanarak saatlik araç sayısını tahmin eden uçtan uca bir makine öğrenmesi modeli ve FastAPI tabanlı tahmin servisi geliştirilmiştir.

## 2. Veri Hazırlama ve Özellik Mühendisliği
- Tekrar eden kayıtlar temizlenmiş, hedef değişkeni (`arac_sayisi`) eksik olan satırlar çıkarılmıştır.
- `sicaklik` eksikleri doğrusal interpolasyon ve medyan ile, `hava_durumu` eksikleri mod ile doldurulmuştur.
- IQR yöntemi kullanılarak sensör arızası kaynaklı aykırı uç değerler temizlenmiştir.
- Zaman bilgisinden `saat`, `haftanin_gunu`, `hafta_sonu`, `tatil_gunu`, `zirve_saat` ve `saat_dilimi` özellikleri türetilmiştir.

## 3. Keşifsel Veri Analizi (EDA)
Histogram, boxplot, korelasyon ısı haritası (heatmap) ve scatter grafikleri `eda_grafikleri.png` dosyasında sunulmuştur. Sabah (07:00–09:00) ve akşam (17:00–19:00) saatlerinde belirgin trafik zirveleri gözlemlenmiştir.

## 4. Model Karşılaştırması
Veri sızıntısını önlemek için ölçeklendirme (`StandardScaler`) ve kategorik kodlama (`OneHotEncoder`) `ColumnTransformer` ve `Pipeline` yapısıyla yalnızca eğitim setine uygulanmıştır.

| Model | CV R² | Train R² | Test R² | Test RMSE | Test MAE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Polinomsal Regresyon (Derece=2) | 0.8680 | 0.8816 | 0.8719 | 33.97 | 27.16 |
| Karar Ağacı Regresörü (Varsayılan) | 0.8397 | 0.9998 | 0.8469 | 37.15 | 29.86 |
| KNN Regresörü | 0.7444 | 0.8148 | 0.7508 | 47.39 | 36.65 |
| Doğrusal Regresyon | 0.7111 | 0.7167 | 0.7246 | 49.82 | 39.70 |

## 5. Hiperparametre Optimizasyonu ve Overfitting Kontrolü
Varsayılan Karar Ağacı modelinde yüksek aşırı öğrenme (`Train R²: 0.9998`, `Test R²: 0.8469`) tespit edilmiştir. 5 katlı çapraz doğrulama (K-Fold CV) ve `GridSearchCV` ile optimize edilen modelde genelleme başarısı belirgin biçimde artmıştır:
- **En İyi Parametreler:** `max_depth=10`, `min_samples_split=20`, `min_samples_leaf=5`
- **CV En İyi R²:** `0.8960`
- **Eğitim R²:** `0.9313`
- **Test R²:** `0.8947`
- **Test RMSE:** `30.81`
- **Test MAE:** `24.25`

Gerçek ve tahmin edilen değerlerin karşılaştırma grafiği `gercek_vs_tahmin.png` dosyasında yer almaktadır.

## 6. API Servisleştirme ve Test Sonucu
Optimize edilen model `en_iyi_model.joblib` olarak kaydedilmiş ve FastAPI (`app.py`) üzerinden `POST /tahmin` uç noktasıyla servisleştirilmiştir.

Örnek test isteği (`saat: 18`, `haftanin_gunu: 4`, `tatil_gunu: 0`, `sicaklik: 16.5`, `yagis_mm: 0`, `kavsak: "K1_E5_Merkez"`, `hava_durumu: "Yagmurlu"`) için dönen **200 OK** yanıtı:
- `tahmini_arac_sayisi`: `421`
- `yogunluk_seviyesi`: `"Yüksek"`
- `zirve_saat_mi`: `true`
