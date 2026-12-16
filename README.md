# موقع Eid Labs

صفحة رئيسية بتعرض التطبيقات، وصفحة تفاصيل لكل تطبيق، ومعاهم `catalog.json` اللي المتجر بيقراه.

## الملفات

| الملف | إيه هو |
| --- | --- |
| `index.html` | الصفحة الرئيسية: HTML + CSS + JS في ملف واحد، من غير أي مكتبة خارجية. |
| `apps/<slug>.html` | صفحة تفاصيل لكل تطبيق (11 صفحة). كل صفحة مستقلة بذاتها — الـCSS والـJS جواها. |
| `build_pages.py` | اللي بيولّد صفحات `apps/`. النصوص كلها جواه. |
| `catalog.json` | بيانات التطبيقات (الحجم، sha256، رقم الإصدار، لينك التحميل). |
| `make_catalog.py` | يبني `catalog.json` من مجلد APKs. |
| `img/` | صور الشاشات اللي بتظهر في صفحة التفاصيل. |
| `downloads/` | مكان ملفات الـAPK على الموقع. |

## تشغيل محلي

```bash
python3 -m http.server 8080
# افتح http://localhost:8080
```

محتاج سيرفر (مش دبل كليك) عشان الصفحات بتقرا `catalog.json` بـ fetch.

## تعديل نصوص صفحة تفاصيل

كل النصوص (النبذة، النقط، ملاحظات) في `build_pages.py` جوه `APPS`. بعد أي تعديل:

```bash
python3 build_pages.py
```

## إضافة صور الشاشات

1. حطّ الصور في `img/` بصيغة webp، عرض أقصى 900 بكسل، وأقل من 150 كيلوبايت للصورة.
2. في `build_pages.py`، ضيف أسماء الملفات لقايمة `images` بتاعة التطبيق:
   `images=["radio-1.webp","radio-2.webp"]`.
3. شغّل `python3 build_pages.py`.

لو القايمة فاضية، قسم الصور مبيظهرش خالص — مفيش صور مكسورة.

## بناء الكتالوج

```bash
python3 make_catalog.py /path/to/apks --base-url https://example.com -o catalog.json
python3 make_catalog.py --self-test     # اختبار على APK وهمي
```

بيقرا `package` و`versionCode` و`versionName` و`minSdk` من `AndroidManifest.xml` (بما فيه الصيغة الثنائية AXML) ببايثون ستاندرد ليبري، ويحسب `size` و`sha256`.

## التخصيص

- **اللغة:** عربي RTL افتراضي، وزرار `EN` بيقلب لإنجليزي LTR. محفوظ في `localStorage`، ونفس الاختيار بيشتغل في الصفحة الرئيسية وصفحات التفاصيل.
- **المظهر:** زي النظام افتراضي، والزرار بيلف زي النظام / فاتح / غامق.
- **اللون:** متغير `--accent` في أول الـCSS (في `index.html` وفي `CSS` جوه `build_pages.py`).
