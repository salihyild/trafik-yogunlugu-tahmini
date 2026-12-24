import numpy as np
import pandas as pd

np.random.seed(42)

tarihler = pd.date_range(start="2025-01-01 00:00:00", periods=4320, freq="h")
kavsaklar = ["K1_E5_Merkez", "K2_TEM_Baglanti", "K3_Sahil_Yolu", "K4_Sanayi_Kavsak"]
hava_durumlari = ["Acik", "Bulutlu", "Yagmurlu", "Sisli", "Karli"]

rows = []
for t in tarihler:
    kavsak = np.random.choice(kavsaklar)
    saat = t.hour
    gun = t.dayofweek  # 0=Pzt ... 6=Paz
    hafta_sonu = int(gun >= 5)
    hava = np.random.choice(hava_durumlari, p=[0.45, 0.25, 0.20, 0.06, 0.04])

    # Sıcaklık mevsimsel + saatlik değişim
    sicaklik = 14 + 10 * np.sin((t.dayofyear - 80) * 2 * np.pi / 365) + 4 * np.sin((saat - 6) * 2 * np.pi / 24) + np.random.normal(0, 2)
    yagis_mm = np.random.exponential(4.0) if hava in ["Yagmurlu", "Karli"] else 0.0

    # Temel araç sayısı simülasyonu (sabah ve akşam zirveleri)
    sabah_zirve = 220 * np.exp(-((saat - 8.5) ** 2) / 5.0)
    aksam_zirve = 260 * np.exp(-((saat - 18.0) ** 2) / 6.0)
    baz = 90 + (0.6 if hafta_sonu else 1.0) * (sabah_zirve + aksam_zirve)

    kavsak_katsayi = {"K1_E5_Merkez": 1.25, "K2_TEM_Baglanti": 1.35, "K3_Sahil_Yolu": 0.85, "K4_Sanayi_Kavsak": 1.05}[kavsak]
    hava_katsayi = {"Acik": 1.0, "Bulutlu": 1.03, "Yagmurlu": 1.15, "Sisli": 1.10, "Karli": 0.78}[hava]

    arac_sayisi = int(max(15, baz * kavsak_katsayi * hava_katsayi + np.random.normal(0, 25)))
    rows.append([t, kavsak, hava, round(sicaklik, 1), round(yagis_mm, 1), arac_sayisi])

df = pd.DataFrame(rows, columns=["tarih_saat", "kavsak", "hava_durumu", "sicaklik", "yagis_mm", "arac_sayisi"])

# Gerçekçi veri problemleri ekle (NaN, tekrar, aykırı değer)
nan_idx = np.random.choice(df.index, size=80, replace=False)
df.loc[nan_idx[:40], "sicaklik"] = np.nan
df.loc[nan_idx[40:65], "hava_durumu"] = np.nan
df.loc[nan_idx[65:], "arac_sayisi"] = np.nan

df.loc[np.random.choice(df.index, size=15, replace=False), "arac_sayisi"] = np.random.randint(950, 1400, size=15)
df = pd.concat([df, df.sample(30, random_state=42)], ignore_index=True)

df.to_csv("trafik_yogunlugu_verisi.csv", index=False)
print("Veri seti oluşturuldu:", df.shape)