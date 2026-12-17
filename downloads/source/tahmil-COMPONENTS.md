# مكونات APK تطبيق «تحميل» 1.1

الفحص اتعمل على الـAPK المنشور من عائلة 1.1 (بناء 20 وقت الفحص):
https://eid-labs.github.io/downloads/com.Eid.downloader-1.1.apk
sha256: `5695a045dddcd1dc31346bc8350321d033835f94be01c6d6b96bc771403a98da` — الحجم 19,917,843 بايت
ونفس مجموعة المكوّنات دي بالظبط موجودة في بناء 22 (الفرق الوحيد بين البناءين شاشة التراخيص جوه التطبيق).

كل صف تحت اتقرأ من الملف المنشور نفسه (قايمة المدخلات + classes.dex + الحزمتين libpython.zip.so و res/raw/ytdlp)، مش من ذاكرة ولا من تخمين.

## مكوّنات مؤكدة

| المكوّن | النسخة | الرخصة | مكانه في الـAPK | المصدر |
| --- | --- | --- | --- | --- |
| youtubedl-android (library + common) | 0.18.1 | GPL-3.0 | classes.dex (com.yausername.*) | https://github.com/JunkFood02/youtubedl-android |
| yt-dlp | 2026.12.12 | Unlicense (public domain) | res/raw/ytdlp (3,080,686 bytes, zipapp) | https://github.com/yt-dlp/yt-dlp/releases/tag/2026.12.12 |
| yt_dlp_ejs (bundled inside the yt-dlp zipapp) | as shipped in yt-dlp 2026.12.12 | Unlicense (part of yt-dlp) | res/raw/ytdlp -> yt_dlp_ejs/ | https://github.com/yt-dlp/yt-dlp |
| CPython runtime + standard library | 3.12 | PSF-2.0 | lib/arm64-v8a/libpython.zip.so -> usr/lib/python3.12/, usr/lib/libpython3.12.so | https://github.com/python/cpython/tree/v3.12.7 |
| OpenSSL (libssl, libcrypto, engines, ossl-modules) | 3.x | Apache-2.0 | libpython.zip.so -> usr/lib/libssl.so, libcrypto.so, engines-3/, ossl-modules/ | https://github.com/openssl/openssl |
| libffi | 3.x | MIT | libpython.zip.so -> usr/lib/libffi.so | https://github.com/libffi/libffi |
| zlib | 1.3.x | Zlib | libpython.zip.so -> usr/lib/libz.so | https://github.com/madler/zlib |
| expat | 2.x | MIT | libpython.zip.so -> usr/lib/libexpat.so | https://github.com/libexpat/libexpat |
| bzip2 | 1.0.x | bzip2-1.0.6 | libpython.zip.so -> usr/lib/libbz2.so | https://sourceware.org/bzip2/ |
| xz / liblzma | 5.x | Public domain | libpython.zip.so -> usr/lib/liblzma.so | https://tukaani.org/xz/ |
| ncurses, panel, menu, form, tinfo | 6.x | X11-style (ncurses licence) | libpython.zip.so -> usr/lib/libncurses*.so, libpanel*.so, libmenu*.so, libform*.so, libtinfo.so | https://invisible-island.net/ncurses/ |
| GNU readline + history | 8.x | GPL-3.0 | libpython.zip.so -> usr/lib/libreadline.so, libhistory.so | https://tiswww.case.edu/php/chet/readline/rltop.html |
| GNU dbm (gdbm, gdbm_compat) | 1.x | GPL-3.0 | libpython.zip.so -> usr/lib/libgdbm.so, libgdbm_compat.so | https://www.gnu.org.ua/software/gdbm/ |
| SQLite | 3.x | Public domain | libpython.zip.so -> usr/lib/libsqlite3.so | https://sqlite.org/ |
| LLVM libc++ (libc++_shared) | 18.x | Apache-2.0 WITH LLVM-exception | libpython.zip.so -> usr/lib/libc++_shared.so | https://github.com/llvm/llvm-project |
| PyCryptodome | 3.x | Public domain (BSD-2 for a few modules) | libpython.zip.so -> usr/lib/python3.12/site-packages/Cryptodome/**/*.so | https://github.com/Legrandin/pycryptodome |
| QuickJS | build dated 2025-04-26 | MIT | lib/arm64-v8a/libqjs.so | https://github.com/quickjs-ng/quickjs |
| Jackson core / databind / annotations | 2.13.4 | Apache-2.0 | classes.dex (com.fasterxml.jackson.*) | https://github.com/FasterXML/jackson |
| Kotlin standard library | 1.7.22 | Apache-2.0 | classes.dex (kotlin.*) | https://github.com/JetBrains/kotlin |
| Apache Commons IO | 2.11.0 | Apache-2.0 | classes.dex (org.apache.commons.io.*) | https://commons.apache.org/proper/commons-io/ |
| Apache Commons Compress | 1.21 | Apache-2.0 | classes.dex (org.apache.commons.compress.*) | https://commons.apache.org/proper/commons-compress/ |
| isoparser (mp4parser) | 1.1.22 | Apache-2.0 | classes.dex (com.googlecode.mp4parser.*, com.coremedia.iso.*) | https://github.com/sannies/mp4parser |
| AspectJ runtime (bundled inside the isoparser jar) | as shipped in isoparser 1.1.22 | EPL-1.0 | classes.dex (org.mp4parser.aspectj.*) | https://www.eclipse.org/aspectj/ |

## محتاج تأكيد قبل الطباعة

* **libcrypt** — libpython.zip.so -> usr/lib/libcrypt.so. Almost certainly libxcrypt (LGPL-2.1) in the Termux build, but the licence has to be confirmed from the exact package recipe before it is printed.
* **libandroid-support, libandroid-posix-semaphore** — libpython.zip.so -> usr/lib/libandroid-support.so, libandroid-posix-semaphore.so. Termux helper libraries. Licence to confirm from termux-packages.
* **libtermcap, libtic, libcurses** — libpython.zip.so -> usr/lib/libtermcap.so, libtic.so, libcurses.so. Symlinks/aliases of the ncurses family; confirm they carry the ncurses licence.

## ملاحظات

* الـAPK المنشور هو نسخة «lite»: **مفيش ffmpeg جواها** (مفيش libffmpeg.so)، فالتزامات FFmpeg مش قايمة على الملف ده. النسخة الكاملة اللي بتتبني محلياً فيها FFmpeg (LGPL-2.1 أو أكتر) ولو اتنشرت هتضيف التزامات إشعارات وسورس زيادة.
* كل ملفات res/ في الـAPK (الأيقونات والـdrawables واللوجو) من صنعنا، مفيش أصول أو خطوط من طرف تالت جواها.
* مفيش AndroidX ولا Gson ولا OkHttp ولا مكتبات Java تانية غير اللي فوق (اتأكدت بالبحث في classes.dex).
* حزمة بايثون فيها `tempfile.py.orig`، يعني نسخة بايثون اللي في المكتبة معمول عليها باتش من بانيها (Termux). ده مهم لبند «السورس المقابل»: المطلوب هو مصدر الباينري ده، مش بس مصدر CPython الرسمي.
