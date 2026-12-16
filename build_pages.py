#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يولّد صفحات تفاصيل التطبيقات (apps/<slug>.html) من البيانات اللي تحت.

    python3 build_pages.py

كل صفحة مستقلة بذاتها: الـCSS والـJS جواها، فمفيش ملفات مشتركة تتكسر.
الصور بتتحط في img/ وبتتضاف من قايمة images لكل تطبيق.
"""
import html
import os
import re

SITE = "https://eid-labs.github.io"
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
OUT_DIR = "apps"

CSS = """
:root{color-scheme:light;--bg:#f6f7f6;--card:#fff;--text:#0f1613;--muted:#5c6862;--line:#e2e7e3;--line-strong:#d3dbd5;--accent:#15803d;--accent-ink:#fff;--accent-soft:#e7f4ec;--accent-line:#bfe3cd;--shadow:0 1px 2px rgba(16,24,20,.04),0 8px 24px -12px rgba(16,24,20,.18);--radius:16px}
html[data-theme=dark]{color-scheme:dark;--bg:#0a0f0c;--card:#111815;--text:#edf2ee;--muted:#9aa8a1;--line:#1f2a24;--line-strong:#2b3a32;--accent:#34d399;--accent-ink:#04170d;--accent-soft:rgba(52,211,153,.12);--accent-line:rgba(52,211,153,.28);--shadow:0 1px 2px rgba(0,0,0,.4),0 10px 30px -14px rgba(0,0,0,.7)}
@media (prefers-color-scheme:dark){html[data-theme=auto]{color-scheme:dark;--bg:#0a0f0c;--card:#111815;--text:#edf2ee;--muted:#9aa8a1;--line:#1f2a24;--line-strong:#2b3a32;--accent:#34d399;--accent-ink:#04170d;--accent-soft:rgba(52,211,153,.12);--accent-line:rgba(52,211,153,.28);--shadow:0 1px 2px rgba(0,0,0,.4),0 10px 30px -14px rgba(0,0,0,.7)}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,"Segoe UI","Noto Sans Arabic","Geeza Pro",Tahoma,sans-serif;font-size:16px;line-height:1.6;-webkit-font-smoothing:antialiased;background-image:radial-gradient(1200px 420px at 50% -180px,var(--accent-soft),transparent 70%);background-repeat:no-repeat}
a{color:inherit}
.wrap{max-width:780px;margin-inline:auto;padding-inline:20px}
.bar{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 86%,transparent);backdrop-filter:saturate(140%) blur(14px);border-bottom:1px solid var(--line)}
.bar .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;height:60px;max-width:1080px}
.brand{text-decoration:none;display:inline-flex;align-items:center;gap:9px}
.mark{width:27px;height:27px;border-radius:8px;background:var(--accent);color:var(--accent-ink);display:grid;place-items:center;font-size:14px;font-weight:800;line-height:1}
.wm{font-weight:800;font-size:16.5px;letter-spacing:-.01em;white-space:nowrap}
.wm b{color:var(--accent);font-weight:800}
.ctrl{display:flex;gap:8px}
.btn-ic{appearance:none;border:1px solid var(--line-strong);background:var(--card);color:var(--text);height:36px;min-width:36px;padding:0 10px;border-radius:11px;font:inherit;font-size:13px;font-weight:600;display:inline-flex;align-items:center;justify-content:center;gap:6px;cursor:pointer;transition:border-color .15s,color .15s,transform .12s}
.btn-ic:hover{border-color:var(--accent);color:var(--accent)}
.btn-ic svg{width:17px;height:17px}
.back{display:inline-flex;align-items:center;gap:6px;margin:22px 0 0;color:var(--muted);text-decoration:none;font-size:13.5px;font-weight:600}
.back:hover{color:var(--accent)}
.back svg{width:15px;height:15px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.hero-card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:18px;margin-top:14px;box-shadow:var(--shadow)}
.hero{display:flex;gap:16px;align-items:flex-start;margin:0}
.ic{flex:0 0 auto;width:62px;height:62px;border-radius:17px;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent);border:1px solid var(--accent-line)}
.ic svg{width:30px;height:30px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
h1{margin:0;font-size:clamp(24px,5vw,34px);line-height:1.25;font-weight:800;letter-spacing:-.01em}
.kind{margin:2px 0 0;font-size:12.5px;color:var(--muted);font-weight:700;letter-spacing:.02em}
.blurb{margin:16px 0 0;font-size:15.5px;color:var(--muted);max-width:60ch}
.meta{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12.5px;color:var(--muted);margin-top:14px;font-variant-numeric:tabular-nums}
.pill{background:var(--card);border:1px solid var(--line);border-radius:7px;padding:1px 8px;font-weight:600}
.na{opacity:.55;font-weight:600}
.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.dl{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:42px;padding:0 22px;border-radius:12px;background:var(--accent);color:var(--accent-ink);font-size:14.5px;font-weight:700;text-decoration:none;border:1px solid transparent;transition:filter .15s,transform .12s}
.dl:hover{filter:brightness(1.06)}
.dl:active{transform:scale(.99)}
.dl svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.dl[aria-disabled=true]{background:transparent;color:var(--muted);border:1px dashed var(--line-strong);pointer-events:none}
.dl.secondary{background:transparent;color:var(--text);border:1px solid var(--line-strong);font-weight:700}
.dl.secondary:hover{border-color:var(--accent);color:var(--accent);filter:none}
html[dir=rtl] .back svg{transform:scaleX(-1)}
.sec{margin-top:34px}
.sec h2{margin:0 0 12px;font-size:13px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
ul.feat{list-style:none;margin:0;padding:0;display:grid;gap:9px}
ul.feat li{position:relative;padding-inline-start:26px;font-size:15px;line-height:1.6}
ul.feat li::before{content:"";position:absolute;inset-inline-start:6px;top:.62em;width:7px;height:7px;border-radius:50%;background:var(--accent);opacity:.85}
.shots{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px}
.shots figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.shots figure.wide{grid-column:span 2}
@media (max-width:560px){.shots figure.wide{grid-column:auto}}
.shots img{display:block;width:100%;height:auto}
.note{margin-top:18px;background:var(--card);border:1px solid var(--line);border-inline-start:3px solid var(--accent);border-radius:12px;padding:12px 14px;font-size:14px;color:var(--muted)}
footer{margin-top:40px;padding:22px 0 34px;border-top:1px solid var(--line);color:var(--muted);font-size:12.5px;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:space-between}
footer a{color:var(--muted);text-decoration:none;border-bottom:1px solid var(--line-strong);padding-bottom:1px}
footer a:hover{color:var(--accent);border-color:var(--accent)}
html[lang=en] .ar{display:none}
html[lang=ar] .en{display:none}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
@media print{.bar{position:static}}
"""

ICO = {
 "radio": '<circle cx="12" cy="12" r="1.8"/><path d="M8.2 8.2a5.4 5.4 0 0 0 0 7.6M15.8 8.2a5.4 5.4 0 0 1 0 7.6M5.2 5.2a9.6 9.6 0 0 0 0 13.6M18.8 5.2a9.6 9.6 0 0 1 0 13.6"/>',
 "podcast": '<rect x="9" y="2.5" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3.5M9 21.5h6"/>',
 "notes": '<path d="M6 3h8.5L19 7.5V21H6z"/><path d="M14 3v5h5M9 12h7M9 16h5"/>',
 "charging": '<path d="M13 2.5 5 13.5h6l-1 8L19 10h-6z"/>',
 "files": '<path d="M3 7.5A2.5 2.5 0 0 1 5.5 5h3.7l2 2.2H18.5A2.5 2.5 0 0 1 21 9.7v8.8A2.5 2.5 0 0 1 18.5 21h-13A2.5 2.5 0 0 1 3 18.5z"/>',
 "launcher": '<rect x="3.5" y="3.5" width="7" height="7" rx="2.2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2.2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2.2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2.2"/>',
 "installer": '<path d="M12 2.8v9.4m0 0 3.8-3.8M12 12.2 8.2 8.4"/><path d="M4 15v3.5A2.5 2.5 0 0 0 6.5 21h11a2.5 2.5 0 0 0 2.5-2.5V15"/>',
 "music": '<circle cx="6.8" cy="18" r="2.6"/><circle cx="17.6" cy="15.6" r="2.6"/><path d="M9.4 18V7.2l10.8-2.2v10.6"/>',
 "download": '<path d="M12 3v11.4m0 0 4.2-4.2M12 14.4 7.8 10.2"/><path d="M4 16.5v3A2.5 2.5 0 0 0 6.5 22h11a2.5 2.5 0 0 0 2.5-2.5v-3"/>',
 "books": '<path d="M12 6.6C10.4 5 8.3 4.4 5.8 4.4v13.2c2.5 0 4.6.6 6.2 2.2 1.6-1.6 3.7-2.2 6.2-2.2V4.4c-2.5 0-4.6.6-6.2 2.2z"/><path d="M12 6.6v13.2"/>',
 "video": '<rect x="3" y="5" width="18" height="14" rx="3.2"/><path d="M10.4 9.4v5.2l4.6-2.6z"/>',
}

APPS = [
 dict(slug="video", pkg="com.Eid.video", name="فيديو", kind_ar="فيديو", kind_en="Video", icon="video",
  blurb_ar="مشغّل فيديو بيفتح ملفاتك من مكتبة بمجلدات ومصغّرات، وبيكمّل من المكان اللي وقفت فيه.",
  blurb_en="A video player that opens your files from a library with folders and thumbnails, and picks up where you stopped.",
  bullets_ar=["مكتبة بمجلدات وشبكة مصغّرات، وتقدر تخفي المجلدات اللي مش عايزها",
              "ترجمة SRT وASS بالعربي",
              "اختيار مسار الصوت والترجمة لو الملف فيه أكتر من واحد",
              "سحب على الشمال للسطوع وعلى اليمين للصوت، وقرصة للتكبير",
              "ضغط مطوّل ×2، ودبل تاتش للتقديم",
              "بيفتح من مدير الملفات وبيكمّل من موضع الوقوف"],
  bullets_en=["A library with folders and a thumbnail grid, and you can hide folders you do not want",
              "Arabic SRT and ASS subtitles",
              "Pick the audio track and subtitle track when a file has more than one",
              "Swipe left for brightness, right for volume, pinch to zoom",
              "Long press for 2x speed, double tap to skip ahead",
              "Opens from a file manager and resumes where you stopped"],
  images=['video-1.webp', 'video-2.webp', 'video-3.webp']),
 dict(slug="books", pkg="com.Eid.books", name="كتبي", kind_ar="كتب", kind_en="Books", icon="books",
  blurb_ar="قارئ للكتب والكتب المصورة: EPUB وPDF وCBZ، بأربع أوضاع قراءة ورف فيه علامات ومجموعات.",
  blurb_en="A reader for books and comics: EPUB, PDF and CBZ, with four reading modes and a shelf with marks and collections.",
  bullets_ar=["EPUB وPDF وكتب مصورة CBZ",
              "أربع أوضاع: نهاري، سيبيا، ليلي، أسود",
              "تحكم في حجم الخط والمسافات والهوامش والسطوع من جوه الكتاب",
              "علامات قراءة ورف فيه بحث ومجموعات",
              "تقليب بالاتجاه العربي، ودبل تاتش للتكبير من غير ما الصفحة تتقلب",
              "نسخة احتياطية للرف والإعدادات في ملف ZIP واحد"],
  bullets_en=["EPUB, PDF and CBZ comics",
              "Four modes: day, sepia, night and black",
              "Control text size, spacing, margins and brightness from inside the book",
              "Bookmarks, plus a shelf with search and collections",
              "Page turning follows the Arabic direction, and double tap zooms without turning the page",
              "One ZIP backup for the shelf and settings"],
  images=['books-1.webp']),
 dict(slug="radio", pkg="com.Eid.radio", name="راديو", kind_ar="راديو", kind_en="Radio", icon="radio",
  blurb_ar="مشغّل إذاعات بيجمع محطات مصر والعالم في قايمة واحدة مقسّمة بالبلد، ومعاه تسجيل مباشر ومؤقّت نوم.",
  blurb_en="A radio player that keeps Egyptian and world stations in one list grouped by country, with live recording and a sleep timer.",
  bullets_ar=["محطات مقسّمة بالبلد، ومصر في الأول",
              "تسجيل أي محطة بتسمعها، والتسجيلات بتتحفظ في مجلد على الموبايل",
              "مؤقّت نوم بيقفل التشغيل لوحده",
              "إضافة محطة برابط، أو استيراد قايمة كاملة من ملف m3u أو pls",
              "بحث بالاسم، وأرقام بتوصلك لمحطة معيّنة بسرعة",
              "بيشتغل في الخلفية ويكمّل لما الشاشة تقفل"],
  bullets_en=["Stations grouped by country, Egypt first",
              "Record whatever station you are on, saved to a folder on your phone",
              "A sleep timer that stops playback on its own",
              "Add a station by link, or import a whole list from an m3u or pls file",
              "Search by name, and number shortcuts that jump you to a station",
              "Keeps playing in the background with the screen off"],
  images=['radio-1.webp', 'radio-2.webp', 'radio-3.webp']),
 dict(slug="podcast", pkg="com.Eid.podcast", name="بودكاست", kind_ar="بودكاست", kind_en="Podcasts", icon="podcast",
  blurb_ar="برامج وحلقات عربية في مكان واحد، تحميل للاستماع أوفلاين، ومتابعة من حيث وقفت.",
  blurb_en="Arabic shows and episodes in one place, downloads for offline listening, and picking up where you stopped.",
  bullets_ar=["برامج عربية متجمّعة ومقسّمة، وكل برنامج بحلقاته",
              "تحميل الحلقات للاستماع من غير إنترنت",
              "المفضلة عشان ترجعلها بسرعة",
              "قسم مسلسلات إذاعية",
              "بيكمّل الحلقة من مكانها ويحفظ اللي سمعته",
              "الصور المصغّرة بتتحمّل مرة وتتخزن على الموبايل"],
  bullets_en=["Arabic shows gathered and grouped, each with its episodes",
              "Download episodes to listen without a connection",
              "Favourites so you can get back to them fast",
              "A section for radio drama series",
              "Resumes an episode where you left it and keeps your progress",
              "Cover images download once and are stored on the phone"],
  images=['podcast-1.webp', 'podcast-2.webp', 'podcast-3.webp']),
 dict(slug="notes", pkg="com.Eid.notes", name="ملاحظاتي", kind_ar="ملاحظات", kind_en="Notes", icon="notes",
  blurb_ar="مفكرة بتفتح على الكتابة على طول، مع بحث فوري في كل ملاحظاتك.",
  blurb_en="A notebook that opens straight into writing, with instant search across all your notes.",
  bullets_ar=["محرر بسيط بعناوين وقوايم وجداول",
              "عدّاد كلمات",
              "بحث فوري في كل الملاحظات",
              "وضع ليلي",
              "الدرج بيمشي مع اتجاه اللغة: يمين في العربي وشمال في الإنجليزي",
              "عربي افتراضي، وتقدر تحوّله إنجليزي من الإعدادات"],
  bullets_en=["A simple editor with headings, lists and tables",
              "Word count",
              "Instant search across every note",
              "Night mode",
              "The drawer follows the language direction: right in Arabic, left in English",
              "Arabic by default, switchable to English from settings"],
  images=['notes-1.webp']),
 dict(slug="charging", pkg="com.Eid.charging", name="الشاحن", kind_ar="بطارية", kind_en="Battery", icon="charging",
  blurb_ar="شاشة بتوريك الشحن وهو شغال: السرعة، الحرارة، والوقت المتوقع.",
  blurb_en="A screen that shows the charge while it is happening: speed, temperature and time to full.",
  bullets_ar=["سرعة الشحن لحظة بلحظة",
              "حرارة البطارية",
              "الوقت المتوقع للاكتمال",
              "تنبيهات لما الشحن يخلص أو الحرارة تعلى",
              "لما قراءة معيّنة مش موثوقة بيقولك كده بدل ما يعرضها كأنها مؤكدة",
              "عربي افتراضي مع اختيار إنجليزي"],
  bullets_en=["Charge speed, moment to moment",
              "Battery temperature",
              "Time to full",
              "Alerts when charging finishes or the temperature climbs",
              "When a reading is not reliable it says so, instead of showing it as certain",
              "Arabic by default, with an English option"],
  images=['charging-1.webp', 'charging-2.webp']),
]

APPS += [
 dict(slug="files", pkg="com.Eid.files", name="ملفاتي", kind_ar="ملفات", kind_en="Files", icon="files",
  blurb_ar="مدير ملفات بشجرة حقيقية، مفضلة وآخر الملفات، وضغط وفك zip.",
  blurb_en="A file manager with a real tree, favourites and recent files, plus zip packing and unpacking.",
  bullets_ar=["تصفّح بالشجرة، وكل مجلد بيفتح شبكة",
              "التطبيقات المثبّتة في تاب لوحده",
              "نسخ ونقل وحذف وتغيير اسم، وتحديد أكتر من ملف مرة واحدة",
              "ضغط وفك zip",
              "مشاركة كذا ملف في مرة واحدة",
              "بحث فوري وترتيب"],
  bullets_en=["Browse as a tree, and every folder opens as a grid",
              "Installed apps in their own tab",
              "Copy, move, delete and rename, with multi-select",
              "Zip and unzip",
              "Share several files at once",
              "Instant search and sorting"],
  images=['files-1.webp', 'files-2.webp']),
 dict(slug="launcher", pkg="com.Eid.launcher", name="ساحة", kind_ar="لانشر", kind_en="Launcher", icon="launcher",
  blurb_ar="لانشر عربي بشاشة رئيسية وصفحات تقدر تزوّدها وترتّبها.",
  blurb_en="An Arabic launcher with a home screen and pages you can add and arrange.",
  bullets_ar=["شاشة رئيسية بساعة وبحث",
              "شبكة فيها تطبيقات الجهاز بأيقوناتها",
              "زوّد صفحات، وعدّل أو احذف اللي مش محتاجها",
              "ترتيب الصفحات بيتحفظ",
              "عربي افتراضي حتى لو لغة الموبايل إنجليزي",
              "الاتجاه والأرقام والساعة بيتقلبوا مع اللغة"],
  bullets_en=["A home screen with a clock and search",
              "A grid of the apps on the device, with their own icons",
              "Add pages, and edit or remove the ones you do not need",
              "Page order is saved",
              "Arabic by default, even when the phone is in English",
              "Direction, numbers and clock follow the language"],
  images=['launcher-1.webp', 'launcher-2.webp']),
 dict(slug="installer", pkg="com.Eid.installer", name="المثبت", kind_ar="تثبيت", kind_en="Installer", icon="installer",
  blurb_ar="بيثبّت التحديثات بصمت عن طريق Shizuku، وبيتأكد من الملف قبل ما يثبّته.",
  blurb_en="Installs updates silently through Shizuku, and checks the file before it installs.",
  bullets_ar=["تثبيت من غير شاشة تأكيد كل مرة، عن طريق Shizuku",
              "فحص اسم الحزمة ورقم النسخة والتوقيع قبل التثبيت",
              "سجل بكل اللي اتثبّت",
              "«ثبّت الملف ده تاني» من السجل",
              "بيقولك تشغّل Shizuku لو كان واقف",
              "مفيش إنترنت ولا صلاحيات زيادة"],
  bullets_en=["Installs without a confirmation screen each time, through Shizuku",
              "Checks package name, version code and signature before installing",
              "A log of everything installed",
              "\"Install this file again\" from the log",
              "Tells you to start Shizuku when it is not running",
              "No internet access and no extra permissions"],
  images=['installer-1.webp']),
 dict(slug="mishghali", pkg="com.Eid.mishghali", name="مشغالي", kind_ar="موسيقى", kind_en="Music", icon="music",
  blurb_ar="مشغّل موسيقى بيقرا من مجلداتك، وقوايم التشغيل بتتحفظ.",
  blurb_en="A music player that reads from your folders and keeps your playlists.",
  bullets_ar=["مكتبة من مجلدات الموبايل",
              "قوايم تشغيل بتتحفظ",
              "تشغيل في الخلفية",
              "بيفتح الملف الصوتي من أي مكان على الموبايل",
              "إعداد مكان الحفظ للنسخ الاحتياطي وتقارير الأخطاء"],
  bullets_en=["A library built from the folders on your phone",
              "Playlists that are saved",
              "Plays in the background",
              "Opens an audio file from anywhere on the phone",
              "A setting for where backups and error reports are saved"],
  images=['mishghali-1.webp','mishghali-2.webp','mishghali-3.webp']),
 dict(slug="download", pkg="com.Eid.downloader", name="تحميل", kind_ar="تحميل", kind_en="Downloader", icon="download",
  blurb_ar="بينزّل فيديو أو صوت من يوتيوب ومواقع تانية، وتختار الجودة قبل ما يبدأ.",
  blurb_en="Downloads video or audio from YouTube and other sites, in the quality you pick.",
  bullets_ar=["اختيار الجودة للفيديو، أو الصوت بس",
              "شاشة تحميلات بتوريك التقدم",
              "تحويل mp3 مقفول افتراضيًا",
              "بيفتح من أي مكان ويحط الملف في مجلد التحميلات"],
  bullets_en=["Pick the quality for video, or audio only",
              "A downloads screen that shows progress",
              "mp3 conversion is off by default",
              "Opens from anywhere and saves into your downloads folder"],
  note_ar="يوتيوب بقى بيطلب تحقق إضافي على معظم الفيديوهات، فمش كل اللينكات هتشتغل، والتطبيق محتاج تحديث مستمر. باقي المواقع والملفات المباشرة أستقر.",
  note_en="YouTube now asks for extra verification on most videos, so not every link will work, and the app needs ongoing updates. Other sites and direct files are steadier.",
  images=['download-1.webp','download-2.webp','download-3.webp']),
]

JS = """
<script>
(function(){
  var qs=new URLSearchParams(location.search);
  var S={
    get:function(k,d){try{return localStorage.getItem(k)||d}catch(e){return d}},
    set:function(k,v){try{localStorage.setItem(k,v)}catch(e){}}
  };
  var theme=qs.get('theme')||S.get('eid-theme','auto');
  var lang=qs.get('lang')||S.get('eid-lang','ar');
  var TICON={
    auto:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="8.2"/><path d="M12 3.8a8.2 8.2 0 0 1 0 16.4z" fill="currentColor" stroke="none"/></svg>',
    light:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.2M12 19.2v2.2M4.4 4.4l1.6 1.6M18 18l1.6 1.6M2.6 12h2.2M19.2 12h2.2M4.4 19.6 6 18M18 6l1.6-1.6"/></svg>',
    dark:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M20 14.2A8.4 8.4 0 0 1 9.8 4a8.6 8.6 0 1 0 10.2 10.2z"/></svg>'
  };
  var T={ar:{theme:'المظهر: ',auto:'زي النظام',light:'فاتح',dark:'غامق',lang:'التبديل للإنجليزي'},
         en:{theme:'Theme: ',auto:'System',light:'Light',dark:'Dark',lang:'Switch to Arabic'}};
  function applyTheme(){
    document.documentElement.dataset.theme=theme;
    var dark=theme==='dark'||(theme==='auto'&&window.matchMedia('(prefers-color-scheme:dark)').matches);
    var m=document.querySelector('meta[name=theme-color]'); if(m)m.setAttribute('content',dark?'#0a0f0c':'#f6f7f6');
    var b=document.getElementById('theme');
    b.innerHTML='<span aria-hidden="true">'+TICON[theme]+'</span>';
    b.setAttribute('aria-label',T[lang].theme+T[lang][theme]);
  }
  function applyLang(){
    document.documentElement.lang=lang;
    document.documentElement.dir=lang==='ar'?'rtl':'ltr';
    var b=document.getElementById('lang');
    b.textContent=lang==='ar'?'EN':'ع';
    b.setAttribute('aria-label',T[lang].lang);
  }
  document.getElementById('theme').addEventListener('click',function(){
    var o=['auto','light','dark']; theme=o[(o.indexOf(theme)+1)%o.length]; S.set('eid-theme',theme); applyTheme();
  });
  document.getElementById('lang').addEventListener('click',function(){
    lang=lang==='ar'?'en':'ar'; S.set('eid-lang',lang); applyLang(); applyTheme();
  });
  window.matchMedia('(prefers-color-scheme:dark)').addEventListener('change',function(){if(theme==='auto')applyTheme()});
  applyLang(); applyTheme();

  // تحديث رقم الإصدار والحجم ولينك التحميل من الكتالوج الحقيقي
  var pkg=document.body.getAttribute('data-pkg');
  fetch('../catalog.json',{cache:'no-store'}).then(function(r){return r.ok?r.json():Promise.reject()}).then(function(j){
    var a=(j.apps||[]).filter(function(x){return x.package===pkg})[0];
    if(!a) return;
    var ver=document.getElementById('ver'), size=document.getElementById('size'), dl=document.getElementById('dl');
    if(ver&&a.versionName) ver.textContent='v'+a.versionName;
    if(size){
      if(a.size>0){ size.textContent = a.size>=1048576 ? (a.size/1048576).toFixed(1)+' MB' : Math.max(1,Math.round(a.size/1024))+' KB'; size.classList.remove('na'); }
    }
    if(dl&&a.url){
      var u=String(a.url);
      dl.href = /^(https?:|\\/)/.test(u) ? u : '../'+u.replace(/^\\.\\//,'');
      dl.removeAttribute('aria-disabled'); dl.removeAttribute('tabindex');
    }
  }).catch(function(){});
})();
</script>
"""

PAGE = """<!doctype html>
<html dir="rtl" lang="ar" data-theme="auto">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{name} — Eid Labs</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Eid Labs">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="{ogtitle}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ogimg}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{ogtitle}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{ogimg}">
<meta name="theme-color" content="#f6f7f6">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%2315803d'/%3E%3Ctext x='16' y='22' font-family='system-ui' font-size='17' font-weight='700' fill='%23fff' text-anchor='middle'%3EE%3C/text%3E%3C/svg%3E">
<style>{css}</style>
</head>
<body data-pkg="{pkg}">
<header class="bar">
  <div class="wrap">
    <a class="brand" href="../index.html" aria-label="Eid Labs" dir="ltr"><span class="mark" aria-hidden="true">E</span><span class="wm">Eid <b>Labs</b></span></a>
    <div class="ctrl">
      <button class="btn-ic" id="lang" type="button" aria-label="Switch language">EN</button>
      <button class="btn-ic" id="theme" type="button" aria-label="Theme"></button>
    </div>
  </div>
</header>
<main class="wrap">
  <a class="back" href="../index.html"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg><span class="ar">كل التطبيقات</span><span class="en">All apps</span></a>
  <section class="hero-card">
  <div class="hero">
    <span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24">{icon}</svg></span>
    <div>
      <h1>{name}</h1>
      {kind_html}
    </div>
  </div>
  <p class="blurb"><span class="ar">{blurb_ar}</span><span class="en">{blurb_en}</span></p>
  <div class="meta">
    <span class="pill" id="ver">{ver}</span>
    <span id="size" class="{size_cls}">{size}</span>
  </div>
  <div class="actions">
    <a class="dl" id="dl" href="{href}"{dl_attr}><span class="ar">تحميل</span><span class="en">Download</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v10m0 0 3.6-3.6M12 14 8.4 10.4"/><path d="M5 18h14"/></svg></a>
    <a class="dl secondary" href="../index.html"><span class="ar">رجوع للتطبيقات</span><span class="en">Back to apps</span></a>
  </div>
  </section>
  <section class="sec">
    <h2><span class="ar">إيه اللي جواه</span><span class="en">What is inside</span></h2>
    {feat_ar}
    {feat_en}
  </section>
  {gallery}
  {note}
  <footer>
    <span>Eid Labs · <span class="ar">٢٠٢٦</span><span class="en">2026</span></span>
    <span><a href="../index.html"><span class="ar">كل التطبيقات</span><span class="en">All apps</span></a></span>
  </footer>
</main>
{js}
</body>
</html>
"""


LATIN = re.compile(r"([A-Za-z][A-Za-z0-9.+#/\-]*[A-Za-z0-9+#]|[A-Za-z])")


def esc(t):
    return html.escape(t, quote=True)


def arb(t):
    """نص عربي: يعزل الكلمات اللاتينية عشان الترتيب ما يتلخبطش في RTL."""
    return LATIN.sub(lambda m: '<bdi dir="ltr">%s</bdi>' % m.group(1), esc(t))


def cls(fn):
    """wide tiles for landscape shots"""
    try:
        from PIL import Image
        with Image.open(os.path.join(IMG_DIR, fn)) as im:
            return ' class="wide"' if im.size[0] > im.size[1] else ""
    except Exception:
        return ""


def dim(fn):
    """width/height attrs so the page doesn't jump while images load."""
    try:
        from PIL import Image
        with Image.open(os.path.join(IMG_DIR, fn)) as im:
            return ' width="%d" height="%d"' % im.size
    except Exception:
        return ""


def build():
    import json
    cat = {}
    if os.path.exists("catalog.json"):
        with open("catalog.json", encoding="utf-8") as f:
            cat = {a["package"]: a for a in json.load(f).get("apps", [])}
    os.makedirs(OUT_DIR, exist_ok=True)
    for a in APPS:
        c = cat.get(a["pkg"], {})
        ver = ("v" + c["versionName"]) if c.get("versionName") else "v—"
        size = ""
        if c.get("size"):
            b = c["size"]
            size = ("%.1f MB" % (b / 1048576.0)) if b >= 1048576 else ("%d KB" % max(1, round(b / 1024.0)))
        size_cls = "" if size else "na"
        size = size or "—"
        url = c.get("url", "")
        href = url if url.startswith("http") else ("../" + url if url else "#")
        dl_attr = "" if url else ' aria-disabled="true" tabindex="-1"'
        gallery = ""
        if a.get("images"):
            figs = "".join(
                '<figure%s><img src="../img/%s" alt="%s" loading="lazy"%s></figure>' % (cls(i), esc(i), esc(a["name"]), dim(i))
                for i in a["images"])
            gallery = ('<section class="sec"><h2><span class="ar">صور من التطبيق</span>'
                       '<span class="en">Screenshots</span></h2><div class="shots">%s</div></section>' % figs)
        note = ""
        if a.get("note_ar"):
            note = ('<div class="note"><span class="ar">%s</span><span class="en">%s</span></div>'
                    % (arb(a["note_ar"]), esc(a.get("note_en", ""))))
        page = PAGE.format(
            name=esc(a["name"]), desc=esc(a["blurb_ar"]), css=CSS, pkg=esc(a["pkg"]),
            url=SITE + "/apps/" + a["slug"] + ".html",
            ogtitle=esc(a["name"] + " — Eid Labs"),
            ogimg=SITE + "/img/og/" + a["slug"] + ".jpg",
            icon=ICO[a["icon"]],
            kind_html=("" if a["kind_ar"] == a["name"] else
                       '<p class="kind"><span class="ar">%s</span><span class="en">%s</span></p>'
                       % (esc(a["kind_ar"]), esc(a["kind_en"]))),
            blurb_ar=arb(a["blurb_ar"]), blurb_en=esc(a["blurb_en"]),
            ver=esc(ver), size=size, size_cls=size_cls, href=esc(href),
            dl_attr=dl_attr,
            feat_ar='<ul class="feat ar">' + "".join("<li>%s</li>" % arb(x) for x in a["bullets_ar"]) + "</ul>",
            feat_en='<ul class="feat en">' + "".join("<li>%s</li>" % esc(x) for x in a["bullets_en"]) + "</ul>",
            gallery=gallery, note=note, js=JS)
        path = os.path.join(OUT_DIR, a["slug"] + ".html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(page)
        print("كتبت %s (%d بايت)" % (path, len(page.encode())))


if __name__ == "__main__":
    build()
