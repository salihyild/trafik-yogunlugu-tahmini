import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Trafik Yoğunluğu Tahmin API", version="1.0")
model = joblib.load("en_iyi_model.joblib")

class TrafikGirdisi(BaseModel):
    saat: int = Field(..., ge=0, le=23, example=18)
    haftanin_gunu: int = Field(..., ge=0, le=6, description="0=Pazartesi, 6=Pazar", example=4)
    tatil_gunu: int = Field(0, ge=0, le=1, example=0)
    sicaklik: float = Field(..., example=16.5)
    yagis_mm: float = Field(0.0, ge=0, example=2.0)
    kavsak: str = Field(..., example="K1_E5_Merkez")
    hava_durumu: str = Field(..., example="Yagmurlu")

def saat_dilimi_bul(s: int) -> str:
    if 0 <= s < 6: return "Gece"
    elif 6 <= s < 12: return "Sabah"
    elif 12 <= s < 18: return "Oglen"
    return "Aksam"

def yogunluk_seviyesi(arac: float) -> str:
    if arac < 150: return "Düşük"
    elif arac < 300: return "Orta"
    elif arac < 450: return "Yüksek"
    return "Çok Yüksek"

@app.get("/")
def ana_sayfa():
    return {"mesaj": "Trafik Yoğunluğu Tahmin API çalışıyor."}

@app.post("/tahmin")
def tahmin_yap(veri: TrafikGirdisi):
    hafta_sonu = int(veri.haftanin_gunu >= 5)
    zirve_saat = int(veri.saat in [7, 8, 9, 17, 18, 19])
    saat_dilimi = saat_dilimi_bul(veri.saat)

    girdi_df = pd.DataFrame([{
        "saat": veri.saat,
        "haftanin_gunu": veri.haftanin_gunu,
        "hafta_sonu": hafta_sonu,
        "tatil_gunu": veri.tatil_gunu,
        "zirve_saat": zirve_saat,
        "sicaklik": veri.sicaklik,
        "yagis_mm": veri.yagis_mm,
        "kavsak": veri.kavsak,
        "hava_durumu": veri.hava_durumu,
        "saat_dilimi": saat_dilimi
    }])

    tahmin = float(model.predict(girdi_df)[0])
    tahmin = max(0, round(tahmin))
    return {
        "tahmini_arac_sayisi": tahmin,
        "yogunluk_seviyesi": yogunluk_seviyesi(tahmin),
        "zirve_saat_mi": bool(zirve_saat)
    }