# Marking demo video (Step 2)

## જોવા માટે

1. ફોલ્ડર ખોલો: `documentation/demo-recording/`
2. **વીડિયો — Step 2 marking:** `marking-demo.webm`
3. **વીડિયો — સંપૂર્ણ પ્રોજેક્ટ (~1–2 મિનિટ):** `full-project-demo.webm` — Chrome / Edge / VLC માં ચલાવો.
3. **આખરી સ્ક્રીનશોટ:** `after-marking.png`
4. **ડેટા પુરાવો (net area):** `regions-after-demo.json` — Main wall પર `net_pixels` બારી/દરવાજા બાદ ઘટે છે.

પહેલા backend `:8001` અને frontend `:5174` ચાલુ હોવા જોઈએ.

## ફરીથી રેકોર્ડ કરવું

```powershell
cd c:\Users\01\OneDrive\Desktop\exterior-house-renovation
pip install playwright
python -m playwright install chromium
python documentation\demo-recording\record_marking_walkthrough.py
```

સ્ક્રિપ્ટ `sample_data\facade.jpg` upload કરે છે, પછી Step A→B→C (wall, 2 windows, door) ક્લિક કરે છે અને **Confirm** દબાવે છે — તમારી ગાઇડ જેવું જ.