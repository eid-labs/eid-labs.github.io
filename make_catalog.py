#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني catalog.json للموقع من مجلد فيه APKs.

Usage:
    python3 make_catalog.py <apk-dir> [-o catalog.json]
    python3 make_catalog.py --self-test

يقرا package و versionCode و versionName و minSdk من AndroidManifest.xml
(بما فيه الصيغة الثنائية AXML) بحساب stdlib بس، ويحسب الحجم و sha256 لكل ملف.
"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys
import zipfile

# ---------- أسماء التطبيقات المعروفة (تتغيّر من --names) ----------
KNOWN_NAMES = {
    "com.Eid.radio": "راديو",
    "com.Eid.podcast": "بودكاست",
    "com.Eid.notes": "ملاحظاتي",
    "com.Eid.charging": "الشاحن",
    "com.Eid.files": "ملفاتي",
    "com.Eid.launcher": "ساحة",
    "com.Eid.installer": "المثبت",
    "com.Eid.mishghali": "مشغالي",
    "com.Eid.downloader": "تحميل",
    "com.Eid.books": "كتبي",
    "com.Eid.video": "فيديو",
}

# resource ids القياسية لخصائص المانيفست
ATTR_VERSION_CODE = 0x0101021B
ATTR_VERSION_NAME = 0x0101021C
ATTR_MIN_SDK = 0x0101020C

TYPE_STRING = 0x03
TYPE_INT_DEC = 0x10
TYPE_INT_HEX = 0x11
TYPE_INT_BOOLEAN = 0x12
NO_ENTRY = 0xFFFFFFFF

RES_STRING_POOL = 0x0001
RES_XML_RESOURCE_MAP = 0x0180
RES_XML_START_ELEMENT = 0x0102
RES_XML_END_ELEMENT = 0x0103


def _u16(b, o):
    return struct.unpack_from("<H", b, o)[0]


def _u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def _read_string_pool(buf, off, header_size):
    count = _u32(buf, off + 8)
    flags = _u32(buf, off + 16)
    strings_start = _u32(buf, off + 20)
    utf8 = bool(flags & 0x100)
    offsets = struct.unpack_from("<%dI" % count, buf, off + header_size)
    base = off + strings_start
    out = []
    for rel in offsets:
        p = base + rel
        if utf8:
            n = buf[p]
            p += 1
            if n & 0x80:
                n = ((n & 0x7F) << 8) | buf[p]
                p += 1
            m = buf[p]
            p += 1
            if m & 0x80:
                m = ((m & 0x7F) << 8) | buf[p]
                p += 1
            out.append(buf[p:p + m].decode("utf-8", "replace"))
        else:
            n = _u16(buf, p)
            p += 2
            if n & 0x8000:
                n = ((n & 0x7FFF) << 16) | _u16(buf, p)
                p += 2
            out.append(buf[p:p + n * 2].decode("utf-16-le", "replace"))
    return out


def _typed_value(buf, data_type, data, raw, pool):
    if data_type == TYPE_STRING:
        return pool[data] if data < len(pool) else None
    if data_type in (TYPE_INT_DEC, TYPE_INT_HEX):
        return data
    if data_type == TYPE_INT_BOOLEAN:
        return bool(data)
    if raw != NO_ENTRY and raw < len(pool):
        return pool[raw]
    return None


def parse_axml(data):
    """يرجّع dict فيه package/versionCode/versionName/minSdk من AndroidManifest ثنائي."""
    if len(data) < 8 or _u16(data, 0) != 0x0003:
        raise ValueError("مش AXML")
    end = min(len(data), _u32(data, 4))
    pool, resmap = [], []
    found = {}
    off = _u16(data, 2)  # header size بتاع ملف الـXML
    while off + 8 <= end:
        typ = _u16(data, off)
        hsize = _u16(data, off + 2)
        size = _u32(data, off + 4)
        if size < 8 or off + size > end:
            break
        if typ == RES_STRING_POOL:
            pool = _read_string_pool(data, off, hsize)
        elif typ == RES_XML_RESOURCE_MAP:
            n = (size - hsize) // 4
            resmap = list(struct.unpack_from("<%dI" % n, data, off + hsize)) if n > 0 else []
        elif typ == RES_XML_START_ELEMENT:
            base = off + hsize
            name_idx = _u32(data, base + 4)
            el = pool[name_idx] if name_idx < len(pool) else ""
            attr_start = _u16(data, base + 8)
            attr_size = _u16(data, base + 10)
            attr_count = _u16(data, base + 12)
            aoff = base + attr_start
            for i in range(attr_count):
                a = aoff + i * attr_size
                if a + 20 > off + size:
                    break
                aname_idx = _u32(data, a + 4)
                raw = _u32(data, a + 8)
                data_type = data[a + 15]
                value_data = _u32(data, a + 16)
                res_id = resmap[aname_idx] if aname_idx < len(resmap) else 0
                aname = pool[aname_idx] if aname_idx < len(pool) else ""
                val = _typed_value(data, data_type, value_data, raw, pool)
                if el == "manifest":
                    if aname == "package" and res_id == 0:
                        found["package"] = val
                    elif res_id == ATTR_VERSION_CODE:
                        found["versionCode"] = val
                    elif res_id == ATTR_VERSION_NAME:
                        found["versionName"] = val
                elif el == "uses-sdk":
                    if res_id == ATTR_MIN_SDK:
                        found["minSdk"] = val
        elif typ == RES_XML_END_ELEMENT and found.get("package") and found.get("versionName"):
            break
        off += size
    return found


def _parse_text_manifest(data):
    import xml.etree.ElementTree as ET

    root = ET.fromstring(data)
    ns = "{http://schemas.android.com/apk/res/android}"
    out = {
        "package": root.get("package"),
        "versionCode": root.get(ns + "versionCode"),
        "versionName": root.get(ns + "versionName"),
    }
    sdk = root.find("uses-sdk")
    if sdk is not None:
        out["minSdk"] = sdk.get(ns + "minSdkVersion")
    return out


def read_manifest(apk_path):
    with zipfile.ZipFile(apk_path) as z:
        data = z.read("AndroidManifest.xml")
    if data[:1] == b"<":
        info = _parse_text_manifest(data)
    else:
        info = parse_axml(data)
    for k in ("versionCode", "minSdk"):
        try:
            info[k] = int(info.get(k) or 0)
        except (TypeError, ValueError):
            info[k] = 0
    info["versionName"] = str(info.get("versionName") or "")
    if not info.get("package"):
        raise ValueError("مفيش package في المانيفست")
    return info


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build(apk_dir, base_url="", url_prefix="downloads/", names=None, changelogs=None, out="catalog.json"):
    from urllib.parse import quote

    names = dict(KNOWN_NAMES, **(names or {}))
    changelogs = changelogs or {}
    best = {}
    for root, _dirs, files in os.walk(apk_dir):
        for fn in sorted(files):
            if not fn.lower().endswith(".apk"):
                continue
            path = os.path.join(root, fn)
            try:
                info = read_manifest(path)
            except Exception as exc:  # ملف تالف أو مش APK
                print("تخطيت %s: %s" % (fn, exc), file=sys.stderr)
                continue
            info["path"] = path
            info["filename"] = fn
            old = best.get(info["package"])
            if old is None or info["versionCode"] >= old["versionCode"]:
                best[info["package"]] = info
    apps = []
    for pkg in sorted(best):
        info = best[pkg]
        rel = url_prefix.rstrip("/") + "/" + quote(info["filename"])
        url = (base_url.rstrip("/") + "/" if base_url else "") + rel
        apps.append({
            "package": pkg,
            "name": names.get(pkg, pkg),
            "versionCode": info["versionCode"],
            "versionName": info["versionName"],
            "url": url,
            "size": os.path.getsize(info["path"]),
            "sha256": sha256_of(info["path"]),
            "changelog": changelogs.get(pkg, ""),
            "minSdk": info.get("minSdk", 0),
        })
    doc = {"apps": apps}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return doc


# ---------- اختبار ذاتي: يبني APK وهمي بصيغة AXML ثنائية ويتأكد من القراءة ----------
def _pool(strings):
    offsets, data = [], b""
    for s in strings:
        offsets.append(len(data))
        raw = s.encode("utf-8")
        u16len = len(s.encode("utf-16-le")) // 2
        data += bytes([u16len, len(raw)]) + raw + b"\x00"
    while len(data) % 4:
        data += b"\x00"
    start = 28 + 4 * len(strings)
    size = start + len(data)
    head = struct.pack("<HHI", RES_STRING_POOL, 28, size)
    head += struct.pack("<IIIII", len(strings), 0, 0x100, start, 0)
    return head + struct.pack("<%dI" % len(strings), *offsets) + data


def _resmap(ids):
    return struct.pack("<HHI", RES_XML_RESOURCE_MAP, 8, 8 + 4 * len(ids)) + struct.pack("<%dI" % len(ids), *ids)


def _elem(name_idx, attrs):
    body = struct.pack("<II", 1, NO_ENTRY) + struct.pack("<II", NO_ENTRY, name_idx)
    body += struct.pack("<HHHHHH", 20, 20, len(attrs), 0, 0, 0)
    for name_a, raw, dtype, dval in attrs:
        body += struct.pack("<III", NO_ENTRY, name_a, raw) + struct.pack("<HBBI", 8, 0, dtype, dval)
    return struct.pack("<HHI", RES_XML_START_ELEMENT, 16, 8 + len(body)) + body


def _self_test():
    strings = ["versionCode", "versionName", "minSdkVersion", "package",
               "manifest", "uses-sdk", "com.Eid.test", "1.2.3"]
    idx = {s: i for i, s in enumerate(strings)}
    manifest = _elem(idx["manifest"], [
        (idx["package"], idx["com.Eid.test"], TYPE_STRING, idx["com.Eid.test"]),
        (idx["versionCode"], NO_ENTRY, TYPE_INT_DEC, 42),
        (idx["versionName"], idx["1.2.3"], TYPE_STRING, idx["1.2.3"]),
    ])
    uses_sdk = _elem(idx["uses-sdk"], [(idx["minSdkVersion"], NO_ENTRY, TYPE_INT_DEC, 24)])
    children = _pool(strings) + _resmap([ATTR_VERSION_CODE, ATTR_VERSION_NAME, ATTR_MIN_SDK]) + manifest + uses_sdk
    axml = struct.pack("<HHI", 0x0003, 8, 8 + len(children)) + children
    tmpdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".selftest")
    os.makedirs(tmpdir, exist_ok=True)
    apk = os.path.join(tmpdir, "test-1.2.3.apk")
    with zipfile.ZipFile(apk, "w") as z:
        z.writestr("AndroidManifest.xml", axml)
        z.writestr("classes.dex", b"\x00" * 16)
    info = read_manifest(apk)
    expected = {"package": "com.Eid.test", "versionCode": 42, "versionName": "1.2.3", "minSdk": 24}
    ok = all(info.get(k) == v for k, v in expected.items())
    print("self-test:", "نجح" if ok else "فشل", info)
    doc = build(tmpdir, base_url="https://example.test", names={"com.Eid.test": "اختبار"}, out=os.path.join(tmpdir, "catalog.json"))
    app = doc["apps"][0]
    print("catalog:", json.dumps(app, ensure_ascii=False))
    ok = ok and app["name"] == "اختبار" and app["url"] == "https://example.test/downloads/test-1.2.3.apk" and app["size"] > 0 and len(app["sha256"]) == 64
    print("self-test:", "نجح بالكامل" if ok else "فشل")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="يبني catalog.json من مجلد APKs")
    ap.add_argument("apk_dir", nargs="?", default=".", help="المجلد اللي فيه الـAPKs (افتراضي: الحالي)")
    ap.add_argument("-o", "--out", default="catalog.json", help="ملف الخروج (افتراضي: catalog.json)")
    ap.add_argument("--base-url", default="", help="دومين الموقع، مثال https://eid.pages.dev")
    ap.add_argument("--url-prefix", default="downloads/", help="مجلد الـAPKs على الموقع (افتراضي: downloads/)")
    ap.add_argument("--names", help="ملف JSON فيه package -> الاسم المعروض")
    ap.add_argument("--changelog", help="ملف JSON فيه package -> سطر التغييرات")
    ap.add_argument("--self-test", action="store_true", help="يشغّل اختبار داخلي على APK وهمي")
    args = ap.parse_args(argv)
    if args.self_test:
        return _self_test()

    def load(path):
        if not path:
            return {}
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    if not os.path.isdir(args.apk_dir):
        print("المجلد مش موجود: %s" % args.apk_dir, file=sys.stderr)
        return 2
    doc = build(args.apk_dir, base_url=args.base_url, url_prefix=args.url_prefix,
                names=load(args.names), changelogs=load(args.changelog), out=args.out)
    print("كتبت %s — %d تطبيق" % (args.out, len(doc["apps"])))
    for a in doc["apps"]:
        print("  %-22s %-10s %8.1f KB  %s" % (a["package"], a["versionName"], a["size"] / 1024.0, a["url"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
