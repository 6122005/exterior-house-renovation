# Region marking — સાચી રીત (દૃશ્ય ગાઇડ)

આ ગાઇડ `sample_data/facade.jpg` જેવી ફોટો પર **કેવી રીતે ક્લિક કરવું** તે બતાવે છે.

## ચિત્રો (પ્રોજેક્ટ ફોલ્ડરમાં ખોલો)

| ફાઇલ | શું દર્શાવે છે |
|------|-----------------|
| `documentation/images/marking-01-main-wall-only.png` | પહેલા **ફક્ત Main wall** (લીલો) |
| `documentation/images/marking-02-add-windows.png` | પછી **Window** (વાદળી) |
| `documentation/images/marking-03-add-door.png` | પછી **Door** (લાલ) |
| `documentation/images/marking-04-legend-all.png` | બધું એકસાથે + legend |

ફરીથી બનાવવા:

```powershell
cd exterior-house-renovation\backend
.\.venv\Scripts\python ..\sample_data\make_marking_guide.py
```

---

## App માં હાથથી શું કરવું (ક્રમ)

### 1) Main wall

1. Step **2 Mark regions**
2. **What are you marking?** → **Main wall**
3. **Start marking** → ફોટો પર **4 કોર્નર** (ઘરની બહારની દીવાલ)
4. **Finish** → **Confirm outline**

```
   ┌─────────────────────────┐
   │      MAIN WALL          │  ← લીલો ચોરસ જેવું
   │   (અંદર બારી/દરવાજો હોય)  │
   └─────────────────────────┘
```

### 2) Window (દરેક બારી અલગ)

1. ટાઇપ → **Window**
2. ફક્ત **બારીના ચાર છેડા** ઘેરો (મોટી દીવાલ ફરીથી દોરવી નહીં)
3. **Finish** → **Confirm outline**
4. બીજી બારી હોય તો **Window** ફરીથી

### 3) Door

1. ટાઇપ → **Door**
2. **દરવાજાના ચાર છેડા** ઘેરો
3. **Finish** → **Confirm outline**

### 4) શું ગણાય?

- **કિંમત / પેઇન્ટ:** માત્ર **લીલી દીવાલ − વાદળી બારી − લાલ દરવાજો**
- **Door/window પર:** material નહીં, preview માં છિદ્ર રહે

---

## ભૂલ ન કરવી

| ❌ | ✅ |
|----|-----|
| ફક્ત એક મોટો wall ચોરસ, door/window અલગ નહીં | Wall + અલગ Window + અલગ Door |
| કાર્ડ ક્લિકથી material (step 4) | દીવાલની row પર dropdown |
| Confirm કર્યા વગર Continue | દરેક region **Confirm outline** |

---

## ઝડપી પ્રેક્ટિસ

Dashboard → **Open sample house** — regions પહેલેથી ભરેલા; તમે જોઈ શકો કે કસ્ટ રિજન કેવા દેખાય છે, પછી **નવો project** પર `facade.jpg` upload કરી ઉપરનો ક્રમ અનુસરો.