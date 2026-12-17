import sys, os, base64
sys.path.insert(0, os.path.dirname(__file__))
from config import PLANETS
from playwright.sync_api import sync_playwright

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts") + "/"
def b64(f): return base64.b64encode(open(FONT + f, "rb").read()).decode()
CSS = f"""
@font-face{{font-family:Cairo;font-weight:400;src:url(data:font/woff2;base64,{b64('cairo-arabic-400-normal.woff2')})}}
@font-face{{font-family:Cairo;font-weight:700;src:url(data:font/woff2;base64,{b64('cairo-arabic-700-normal.woff2')})}}
@font-face{{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,{b64('cairo-arabic-900-normal.woff2')})}}
@font-face{{font-family:CairoL;font-weight:700;src:url(data:font/woff2;base64,{b64('cairo-latin-700-normal.woff2')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{background:transparent}}
body{{font-family:Cairo,CairoL,sans-serif;direction:rtl;color:#fff}}
#c{{display:flex;flex-direction:column;align-items:stretch;justify-content:center}}
.panel{{background:linear-gradient(160deg,rgba(18,24,72,.94),rgba(40,18,90,.92));border-radius:56px;
  border:6px solid rgba(120,220,255,.85);box-shadow:0 0 0 4px rgba(170,120,255,.55) inset,0 0 40px rgba(90,200,255,.6);
  padding:56px 64px}}
.gold{{color:#ffd45c;text-shadow:0 0 18px rgba(255,190,60,.6)}}
.cyan{{color:#7fe8ff}}
h1{{font-weight:900;font-size:84px;line-height:1.25;text-align:center}}
p{{font-size:50px;line-height:1.7;font-weight:700}}
.btn{{border-radius:999px;text-align:center;font-weight:900;font-size:78px;padding:18px 40px;
  border:6px solid #fff;box-shadow:0 0 36px rgba(255,255,255,.5)}}
"""

def page(w, h, body):
    return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body><div id=c style='width:{w}px'>{body}</div></body></html>"

PERIOD = {"mercury": "88 يومًا", "venus": "225 يومًا", "earth": "365 يومًا تقريبًا", "mars": "687 يومًا",
          "jupiter": "نحو 12 سنة", "saturn": "نحو 29 سنة", "uranus": "نحو 84 سنة", "neptune": "نحو 165 سنة"}
PCOL = {"mercury": "#9a9590", "venus": "#efcf86", "earth": "#2f7fe0", "mars": "#d65a2c", "jupiter": "#d9a36f",
        "saturn": "#ecd59a", "uranus": "#8fe3ea", "neptune": "#3b5fe0"}

def btn(text, grad, extra=""):
    return f"<div class=btn style='background:{grad};{extra}'>{text}</div>"

IMGS = {}
IMGS["title_main"] = (1800, 330, """<div style="text-align:center"><div class=gold style="font-weight:900;font-size:136px;line-height:1.35;white-space:nowrap;
 text-shadow:0 0 10px #ffb52e,0 6px 0 #6a2fd6,0 0 40px #8f5cff;">مختبر مستكشف الكواكب</div></div>""")
IMGS["welcome_panel"] = (1600, 1000, """<div class=panel style="height:100%"><h1 class=gold style="font-size:92px">مختبر مستكشف الكواكب</h1>
<p style="margin-top:28px;font-size:56px">مرحبًا أيها المستكشف الصغير! اكتشف العلماء كوكبًا جديدًا، ونحتاج إلى مساعدتك للتنبؤ بالمدة التي يستغرقها في الدوران حول الشمس.</p>
<p style="margin-top:18px;font-size:56px" class=cyan>استكشف النظام الشمسي، واكتشف العلاقة بين بُعد الكوكب عن الشمس ومدة دورانه.</p></div>""")
IMGS["label_start"] = (900, 210, btn("ابدأ المهمة 🚀", "linear-gradient(90deg,#ffb52e,#ffd96a)", "color:#2a1060"))
IMGS["label_sun"] = (520, 170, btn("الشمس ☀", "linear-gradient(90deg,#ff8a1c,#ffd23f)", "color:#3a1500"))

rows = "".join(
    f"<tr><td style='width:90px'><span style='display:inline-block;width:62px;height:62px;border-radius:50%;background:{PCOL[pid]};box-shadow:0 0 16px {PCOL[pid]}'></span></td>"
    f"<td class=gold style='font-weight:900'>{i+1}</td><td style='font-weight:900'>{ar}</td><td class=cyan>{PERIOD[pid]}</td></tr>"
    for i, (pid, ar, *_r) in enumerate(PLANETS))
IMGS["info_board"] = (1400, 1560, f"""<div class=panel style="height:100%"><h1 class=gold>محطة استكشاف النظام الشمسي</h1>
<table style="width:100%;margin-top:20px;font-size:54px;border-collapse:collapse;line-height:1.55">
<tr style="font-size:40px;color:#c9b8ff"><td></td><td>الترتيب</td><td>الكوكب</td><td>مدة الدوران حول الشمس</td></tr>{rows}</table>
<p style="font-size:42px;margin-top:22px;text-align:center" class=cyan>👆 اضغط على أي كوكب لتظهر بطاقته</p></div>""")
IMGS["label_scale_note"] = (1900, 190, """<div style="background:rgba(10,14,40,.9);border:4px solid #ffd45c;border-radius:40px;padding:18px 34px;
 font-size:46px;font-weight:700;text-align:center;white-space:nowrap">⚠ النموذج تمثيلي: الأحجام والمسافات وسرعات الحركة ليست بالمقياس الحقيقي</div>""")

def bar(name, color, dist_w, dist_t, per_w, per_t):
    return f"""<div style="margin-top:22px"><div style="font-size:54px;font-weight:900"><span style="display:inline-block;width:46px;height:46px;border-radius:50%;background:{color};vertical-align:middle;margin-left:14px"></span>{name}</div>
<div style="display:flex;gap:16px;align-items:center;font-size:36px;margin-top:6px"><span style="width:330px;flex:none;color:#c9b8ff">البعد عن الشمس</span><span style="height:34px;width:{dist_w}px;background:linear-gradient(90deg,#3fd2ff,#7fe8ff);border-radius:20px;flex:none"></span><span style="white-space:nowrap">{dist_t}</span></div>
<div style="display:flex;gap:16px;align-items:center;font-size:36px"><span style="width:330px;flex:none;color:#c9b8ff">مدة الدوران</span><span style="height:34px;width:{per_w}px;background:linear-gradient(90deg,#ffb52e,#ffd96a);border-radius:20px;flex:none"></span><span style="white-space:nowrap">{per_t}</span></div></div>"""
IMGS["pattern_board"] = (1400, 1300, f"""<div class=panel style="height:100%"><h1 class=gold>محطة اكتشاف النمط 🔍</h1>
{bar('عطارد', PCOL['mercury'], 40, 'قريب جدًا', 30, '88 يومًا')}
{bar('الأرض', PCOL['earth'], 110, 'أبعد قليلًا', 90, '365 يومًا')}
{bar('نبتون', PCOL['neptune'], 560, 'بعيد جدًا', 600, 'نحو 165 سنة')}
<div style="margin-top:34px;background:rgba(255,212,92,.14);border:4px dashed #ffd45c;border-radius:30px;padding:20px 30px;font-size:50px;font-weight:900;text-align:center">
لاحظ حركة الكواكب، ثم أجب:<br><span class=gold>ماذا يحدث لمدة دوران الكوكب حول الشمس كلما ابتعد عنها؟</span></div></div>""")
for k, t in enumerate(["تقل مدة الدوران", "تزداد مدة الدوران", "تبقى مدة الدوران ثابتة"], 1):
    letter = "أبج"[k - 1]
    IMGS[f"pattern_opt_{k}"] = (1000, 200, f"""<div class=btn style="background:linear-gradient(90deg,#2b2f8a,#5b2fb5);font-size:64px;border-color:#7fe8ff;display:flex;align-items:center;gap:26px">
<span style="background:#ffd45c;color:#2a1060;border-radius:50%;width:96px;height:96px;display:inline-flex;align-items:center;justify-content:center">{letter}</span><span>{t}</span></div>""")
IMGS["xstation_board"] = (1400, 980, """<div class=panel style="height:100%;border-color:#c79bff"><h1 class=gold>محطة الكوكب المجهول</h1>
<div style="text-align:center;font-size:96px;font-weight:900;color:#d7b4ff;text-shadow:0 0 26px #a45cff">الكوكب X 🪐</div>
<p style="font-size:50px">يظهر الكوكب X في خمسة مواقع مختلفة بين مدارات الكواكب.</p>
<p style="font-size:50px" class=cyan>اضغط على رقم المهمة فوق الكوكب البنفسجي، ثم تنبأ: كم يستغرق ليدور حول الشمس؟</p></div>""")
for k in range(1, 6):
    IMGS[f"x_num_{k}"] = (420, 170, f"""<div class=btn style="background:linear-gradient(90deg,#7a3cff,#b07bff);font-size:70px;padding:10px 30px">المهمة {k}</div>""")
IMGS["label_planet_x"] = (640, 180, btn("الكوكب X ؟", "linear-gradient(90deg,#7a3cff,#c79bff)"))
IMGS["label_orbits"] = (1000, 210, btn("تشغيل الحركة وإيقافها ⏯", "linear-gradient(90deg,#14a5d6,#7fe8ff)", "color:#081640;font-size:66px"))
IMGS["label_result"] = (900, 210, btn("النتيجة والشهادة 🏅", "linear-gradient(90deg,#ffb52e,#ffd96a)", "color:#2a1060"))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(device_scale_factor=1)
    for name, (w, h, body) in IMGS.items():
        pg.set_viewport_size({"width": w, "height": h})
        pg.set_content(page(w, h, body)); pg.wait_for_timeout(120)
        pg.locator("#c").screenshot(path=os.path.join(OUT, name + ".png"), omit_background=True)
    b.close()
print(len(IMGS), "images")
