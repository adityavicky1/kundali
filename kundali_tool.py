#!/usr/bin/env python3
"""
Hindi Kundali PDF Generator (demo)
----------------------------------
Generates a Hindi birth-chart report (Lagna & Chandra kundali in North Indian
style, planet table, panchang / avakhada details, Vimshottari dasha) as HTML
and PDF.

Usage examples
  python kundali_tool.py --name "Aditya" --date 1985-04-21 --time 23:45 --place "Bihar Sharif"
  python kundali_tool.py --name "Ram" --date 1990-01-15 --time 06:30 --lat 26.85 --lon 80.95 --place "Lucknow"
  python kundali_tool.py ... --brand "Pt. Sharma Jyotish Kendra | 98xxxxxxxx"

Accuracy
  * If `pyswisseph` is installed (pip install pyswisseph) it is used automatically
    (professional accuracy).
  * Otherwise a built-in astronomical model is used (planets within a few
    arc-minutes) - fine for a demo, but install pyswisseph before selling reports.
  * Ayanamsa: Lahiri (Chitrapaksha). Houses: whole-sign (Vedic standard).

PDF output needs Google Chrome / Chromium installed (used headless to print the
HTML so that Hindi text renders correctly). Without Chrome you still get the
HTML file, which you can open in a browser and "Print -> Save as PDF".
"""
import argparse
import datetime as dt
import math
import os
import shutil
import subprocess
import sys

# ----------------------------------------------------------------- tables ----
RASHI = ['मेष', 'वृषभ', 'मिथुन', 'कर्क', 'सिंह', 'कन्या', 'तुला', 'वृश्चिक',
         'धनु', 'मकर', 'कुंभ', 'मीन']
RASHI_LORD = ['मंगल', 'शुक्र', 'बुध', 'चंद्र', 'सूर्य', 'बुध', 'शुक्र', 'मंगल',
              'गुरु', 'शनि', 'शनि', 'गुरु']
NAK = ['अश्विनी', 'भरणी', 'कृत्तिका', 'रोहिणी', 'मृगशिरा', 'आर्द्रा', 'पुनर्वसु',
       'पुष्य', 'आश्लेषा', 'मघा', 'पूर्वा फाल्गुनी', 'उत्तरा फाल्गुनी', 'हस्त',
       'चित्रा', 'स्वाति', 'विशाखा', 'अनुराधा', 'ज्येष्ठा', 'मूल', 'पूर्वाषाढ़ा',
       'उत्तराषाढ़ा', 'श्रवण', 'धनिष्ठा', 'शतभिषा', 'पूर्वा भाद्रपद',
       'उत्तरा भाद्रपद', 'रेवती']
NAAM_AKSHAR = [
    'चु चे चो ला', 'ली लू ले लो', 'अ ई उ ए', 'ओ वा वी वु', 'वे वो का की',
    'कु घ ङ छ', 'के को हा ही', 'हु हे हो डा', 'डी डू डे डो', 'मा मी मू मे',
    'मो टा टी टू', 'टे टो पा पी', 'पू ष ण ठ', 'पे पो रा री', 'रू रे रो ता',
    'ती तू ते तो', 'ना नी नू ने', 'नो या यी यू', 'ये यो भा भी', 'भू धा फा ढा',
    'भे भो जा जी', 'खी खू खे खो', 'गा गी गु गे', 'गो सा सी सू', 'से सो दा दी',
    'दू थ झ ञ', 'दे दो चा ची']
GANA = 'देव मनुष्य राक्षस'.split()
NAK_GANA = [0, 1, 2, 1, 0, 1, 0, 0, 2, 2, 1, 1, 0, 2, 0, 2, 0, 2, 2, 1, 1, 0, 2, 2, 1, 1, 0]
NADI = 'आदि मध्य अन्त्य'.split()
NAK_NADI = [0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2]
NAK_YONI = ['अश्व', 'गज', 'मेष', 'सर्प', 'सर्प', 'श्वान', 'मार्जार', 'मेष', 'मार्जार',
            'मूषक', 'मूषक', 'गौ', 'महिष', 'व्याघ्र', 'महिष', 'व्याघ्र', 'मृग', 'मृग',
            'श्वान', 'वानर', 'नकुल', 'वानर', 'सिंह', 'अश्व', 'सिंह', 'गौ', 'गज']
VARNA_BY_SIGN = ['क्षत्रिय', 'वैश्य', 'शूद्र', 'ब्राह्मण'] * 3
TITHI = ['प्रतिपदा', 'द्वितीया', 'तृतीया', 'चतुर्थी', 'पंचमी', 'षष्ठी', 'सप्तमी',
         'अष्टमी', 'नवमी', 'दशमी', 'एकादशी', 'द्वादशी', 'त्रयोदशी', 'चतुर्दशी']
YOGA = ['विष्कुम्भ', 'प्रीति', 'आयुष्मान', 'सौभाग्य', 'शोभन', 'अतिगण्ड', 'सुकर्मा',
        'धृति', 'शूल', 'गण्ड', 'वृद्धि', 'ध्रुव', 'व्याघात', 'हर्षण', 'वज्र', 'सिद्धि',
        'व्यतीपात', 'वरीयान', 'परिघ', 'शिव', 'सिद्ध', 'साध्य', 'शुभ', 'शुक्ल',
        'ब्रह्म', 'ऐन्द्र', 'वैधृति']
KARANA_MOVABLE = ['बव', 'बालव', 'कौलव', 'तैतिल', 'गर', 'वणिज', 'विष्टि (भद्रा)']
VAAR = ['सोमवार', 'मंगलवार', 'बुधवार', 'गुरुवार', 'शुक्रवार', 'शनिवार', 'रविवार']

PLANETS = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']
P_HI = dict(zip(PLANETS, ['सूर्य', 'चंद्र', 'मंगल', 'बुध', 'गुरु', 'शुक्र', 'शनि', 'राहु', 'केतु']))
P_AB = dict(zip(PLANETS, ['सू', 'चं', 'मं', 'बु', 'गु', 'शु', 'श', 'रा', 'के']))
EXALT = {'Sun': 0, 'Moon': 1, 'Mars': 9, 'Mercury': 5, 'Jupiter': 3, 'Venus': 11, 'Saturn': 6}
OWN = {'Sun': [4], 'Moon': [3], 'Mars': [0, 7], 'Mercury': [2, 5], 'Jupiter': [8, 11],
       'Venus': [1, 6], 'Saturn': [9, 10]}

DASHA_LORDS = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']
DASHA_YEARS = {'Ketu': 7, 'Venus': 20, 'Sun': 6, 'Moon': 10, 'Mars': 7, 'Rahu': 18,
               'Jupiter': 16, 'Saturn': 19, 'Mercury': 17}

CITIES = {  # name: (lat, lon)
    'bihar sharif': (25.1982, 85.5180), 'patna': (25.5941, 85.1376), 'gaya': (24.7955, 85.0002),
    'nalanda': (25.1357, 85.4436), 'muzaffarpur': (26.1209, 85.3647), 'bhagalpur': (25.2425, 86.9842),
    'darbhanga': (26.1542, 85.8918), 'ranchi': (23.3441, 85.3096), 'jamshedpur': (22.8046, 86.2029),
    'dhanbad': (23.7957, 86.4304), 'delhi': (28.6139, 77.2090), 'new delhi': (28.6139, 77.2090),
    'mumbai': (19.0760, 72.8777), 'kolkata': (22.5726, 88.3639), 'chennai': (13.0827, 80.2707),
    'bengaluru': (12.9716, 77.5946), 'bangalore': (12.9716, 77.5946), 'hyderabad': (17.3850, 78.4867),
    'pune': (18.5204, 73.8567), 'ahmedabad': (23.0225, 72.5714), 'jaipur': (26.9124, 75.7873),
    'lucknow': (26.8467, 80.9462), 'kanpur': (26.4499, 80.3319), 'varanasi': (25.3176, 82.9739),
    'prayagraj': (25.4358, 81.8463), 'allahabad': (25.4358, 81.8463), 'gorakhpur': (26.7606, 83.3732),
    'bhopal': (23.2599, 77.4126), 'indore': (22.7196, 75.8577), 'raipur': (21.2514, 81.6296),
    'bhubaneswar': (20.2961, 85.8245), 'chandigarh': (30.7333, 76.7794), 'dehradun': (30.3165, 78.0322),
    'nagpur': (21.1458, 79.0882), 'surat': (21.1702, 72.8311), 'guwahati': (26.1445, 91.7362),
    'raigarh': (21.8974, 83.3950), 'angul': (20.8400, 85.1018), 'ujjain': (23.1765, 75.7885),
}


def rev(x):
    return x % 360.0


def sind(x): return math.sin(math.radians(x))
def cosd(x): return math.cos(math.radians(x))
def atan2d(y, x): return math.degrees(math.atan2(y, x))


def julian_day(utc):
    y, m = utc.year, utc.month
    d = utc.day + (utc.hour + utc.minute / 60 + utc.second / 3600) / 24
    if m <= 2:
        y -= 1; m += 12
    a = y // 100; b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5


def lahiri_ayanamsa(jd):
    return 23.8531 + (50.2788 / 3600) * ((jd - 2451545.0) / 365.25)


# ----------------------------------------------------- built-in ephemeris ----
def _elements(name, d):
    E = {
        'Sun': (0, 0, 282.9404 + 4.70935e-5 * d, 1.0, 0.016709 - 1.151e-9 * d, 356.0470 + 0.9856002585 * d),
        'Moon': (125.1228 - 0.0529538083 * d, 5.1454, 318.0634 + 0.1643573223 * d, 60.2666, 0.054900, 115.3654 + 13.0649929509 * d),
        'Mercury': (48.3313 + 3.24587e-5 * d, 7.0047 + 5.00e-8 * d, 29.1241 + 1.01444e-5 * d, 0.387098, 0.205635 + 5.59e-10 * d, 168.6562 + 4.0923344368 * d),
        'Venus': (76.6799 + 2.46590e-5 * d, 3.3946 + 2.75e-8 * d, 54.8910 + 1.38374e-5 * d, 0.723330, 0.006773 - 1.302e-9 * d, 48.0052 + 1.6021302244 * d),
        'Mars': (49.5574 + 2.11081e-5 * d, 1.8497 - 1.78e-8 * d, 286.5016 + 2.92961e-5 * d, 1.523688, 0.093405 + 2.516e-9 * d, 18.6021 + 0.5240207766 * d),
        'Jupiter': (100.4542 + 2.76854e-5 * d, 1.3030 - 1.557e-7 * d, 273.8777 + 1.64505e-5 * d, 5.20256, 0.048498 + 4.469e-9 * d, 19.8950 + 0.0830853001 * d),
        'Saturn': (113.6634 + 2.38980e-5 * d, 2.4886 - 1.081e-7 * d, 339.3939 + 2.97661e-5 * d, 9.55475, 0.055546 - 9.499e-9 * d, 316.9670 + 0.0334442282 * d),
    }
    return E[name]


def _helio(name, d):
    N, i, w, a, e, M = _elements(name, d)
    M = rev(M)
    E = M + math.degrees(e) * sind(M) * (1 + e * cosd(M))
    for _ in range(30):
        E -= (E - math.degrees(e) * sind(E) - M) / (1 - e * cosd(E))
    xv = a * (cosd(E) - e); yv = a * math.sqrt(1 - e * e) * sind(E)
    v = atan2d(yv, xv); r = math.hypot(xv, yv)
    x = r * (cosd(N) * cosd(v + w) - sind(N) * sind(v + w) * cosd(i))
    y = r * (sind(N) * cosd(v + w) + cosd(N) * sind(v + w) * cosd(i))
    z = r * sind(v + w) * sind(i)
    return x, y, z, M, w, N


def _tropical_builtin(d):
    """Geocentric tropical ecliptic longitudes; d = days from 1999-12-31 0h UT."""
    out = {}
    xs, ys, _, Ms, ws, _ = _helio('Sun', d)
    out['Sun'] = rev(atan2d(ys, xs))
    xm, ym, _, Mm, wm, Nm = _helio('Moon', d)
    Ls = rev(Ms + ws); Lm = rev(Mm + wm + Nm); D = Lm - Ls; F = Lm - Nm
    out['Moon'] = rev(atan2d(ym, xm)
                      - 1.274 * sind(Mm - 2 * D) + 0.658 * sind(2 * D) - 0.186 * sind(Ms)
                      - 0.059 * sind(2 * Mm - 2 * D) - 0.057 * sind(Mm - 2 * D + Ms)
                      + 0.053 * sind(Mm + 2 * D) + 0.046 * sind(2 * D - Ms) + 0.041 * sind(Mm - Ms)
                      - 0.035 * sind(D) - 0.031 * sind(Mm + Ms) - 0.015 * sind(2 * F - 2 * D)
                      + 0.011 * sind(Mm - 4 * D))
    Mj = rev(_elements('Jupiter', d)[5]); Msa = rev(_elements('Saturn', d)[5])
    for p in ['Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn']:
        x, y, z, *_ = _helio(p, d)
        if p in ('Jupiter', 'Saturn'):
            lh = atan2d(y, x); bh = atan2d(z, math.hypot(x, y)); r = math.sqrt(x * x + y * y + z * z)
            if p == 'Jupiter':
                lh += (-0.332 * sind(2 * Mj - 5 * Msa - 67.6) - 0.056 * sind(2 * Mj - 2 * Msa + 21)
                       + 0.042 * sind(3 * Mj - 5 * Msa + 21) - 0.036 * sind(Mj - 2 * Msa)
                       + 0.022 * cosd(Mj - Msa) + 0.023 * sind(2 * Mj - 3 * Msa + 52)
                       - 0.016 * sind(Mj - 5 * Msa - 69))
            else:
                lh += (0.812 * sind(2 * Mj - 5 * Msa - 67.6) - 0.229 * cosd(2 * Mj - 4 * Msa - 2)
                       + 0.119 * sind(Mj - 2 * Msa - 3) + 0.046 * sind(2 * Mj - 6 * Msa - 69)
                       + 0.014 * sind(Mj - 3 * Msa + 32))
            x = r * cosd(lh) * cosd(bh); y = r * sind(lh) * cosd(bh)
        out[p] = rev(atan2d(y + ys, x + xs))
    T = d / 36525.0 - 0.0000547  # centuries from J2000
    out['Rahu'] = rev(125.04452 - 1934.136261 * T + 0.0020708 * T * T)
    return out


def compute_builtin(jd, lat, lon):
    d = jd - 2451543.5
    trop = _tropical_builtin(d)
    before, after = _tropical_builtin(d - 1), _tropical_builtin(d + 1)
    retro = {p: ((after[p] - before[p] + 540) % 360 - 180) < 0
             for p in ['Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn']}
    T = (jd - 2451545.0) / 36525
    gmst = rev(280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * T * T)
    lst = rev(gmst + lon)
    eps = 23.4393 - 3.563e-7 * d
    asc = rev(atan2d(cosd(lst), -(sind(lst) * cosd(eps) + math.tan(math.radians(lat)) * sind(eps))))
    ayan = lahiri_ayanamsa(jd)
    sid = {p: rev(v - ayan) for p, v in trop.items()}
    sid['Ketu'] = rev(sid['Rahu'] + 180)
    return sid, rev(asc - ayan), retro, ayan, 'अंतर्निहित गणना (built-in)'


def compute_swisseph(jd, lat, lon):
    import swisseph as swe
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flag = swe.FLG_SIDEREAL | swe.FLG_SPEED
    ids = {'Sun': swe.SUN, 'Moon': swe.MOON, 'Mars': swe.MARS, 'Mercury': swe.MERCURY,
           'Jupiter': swe.JUPITER, 'Venus': swe.VENUS, 'Saturn': swe.SATURN, 'Rahu': swe.MEAN_NODE}
    sid, retro = {}, {}
    for p, pid in ids.items():
        xx = swe.calc_ut(jd, pid, flag)[0]
        sid[p] = rev(xx[0])
        if p not in ('Sun', 'Moon', 'Rahu'):
            retro[p] = xx[3] < 0
    sid['Ketu'] = rev(sid['Rahu'] + 180)
    asc = swe.houses_ex(jd, lat, lon, b'W', swe.FLG_SIDEREAL)[1][0]
    return sid, rev(asc), retro, swe.get_ayanamsa_ut(jd), 'Swiss Ephemeris'


def compute(jd, lat, lon):
    try:
        return compute_swisseph(jd, lat, lon)
    except Exception:
        return compute_builtin(jd, lat, lon)


# ------------------------------------------------------------- analysis ----
def dms(x):
    deg = int(x); m = int(round((x - deg) * 60))
    if m == 60:
        deg += 1; m = 0
    return f"{deg}°{m:02d}′"


def dignity(p, sign):
    if p in EXALT:
        if sign == EXALT[p]:
            return 'उच्च'
        if sign == (EXALT[p] + 6) % 12:
            return 'नीच'
        if sign in OWN[p]:
            return 'स्वराशि'
    return ''


def nak_info(lon):
    span = 360 / 27
    n = int(lon // span)
    pada = int((lon % span) // (span / 4)) + 1
    return n, pada


def vimshottari(moon_lon, birth_local, today):
    span = 360 / 27
    n = int(moon_lon // span)
    frac = (moon_lon % span) / span
    start = n % 9
    first = DASHA_LORDS[start]
    yr = dt.timedelta(days=365.25)
    # back-calculate the (virtual) start of the birth mahadasha
    t = birth_local - DASHA_YEARS[first] * frac * yr
    mds = []
    for i in range(9):
        lord = DASHA_LORDS[(start + i) % 9]
        end = t + DASHA_YEARS[lord] * yr
        mds.append((lord, t, end))
        t = end
    current = next((m for m in mds if m[1] <= today < m[2]), mds[0])
    lord, s, _ = current
    ads, at = [], s
    for i in range(9):
        sub = DASHA_LORDS[(DASHA_LORDS.index(lord) + i) % 9]
        ae = at + DASHA_YEARS[lord] * DASHA_YEARS[sub] / 120 * yr
        ads.append((sub, at, ae))
        at = ae
    balance = DASHA_YEARS[first] * (1 - frac)
    return mds, current, ads, first, balance


def build_data(name, birth_local, tz, lat, lon, place, today=None):
    today = today or dt.datetime.now()
    utc = birth_local - dt.timedelta(hours=tz)
    jd = julian_day(utc)
    sid, asc, retro, ayan, engine = compute(jd, lat, lon)
    lag = int(asc // 30)
    planets = []
    for p in PLANETS:
        lonp = sid[p]; s = int(lonp // 30); n, pada = nak_info(lonp)
        status = ', '.join(x for x in [dignity(p, s), 'वक्री' if retro.get(p) else ''] if x)
        planets.append(dict(key=p, name=P_HI[p], ab=P_AB[p], sign=s, deg=dms(lonp % 30), lon=lonp,
                            nak=f"{NAK[n]} ({pada})", house=(s - lag) % 12 + 1,
                            status=status, retro=bool(retro.get(p))))
    moon = sid['Moon']; msign = int(moon // 30); mn, mpada = nak_info(moon)
    elong = rev(sid['Moon'] - sid['Sun'])
    t = int(elong // 12)
    paksha = 'शुक्ल' if t < 15 else 'कृष्ण'
    tname = 'पूर्णिमा' if t == 14 else 'अमावस्या' if t == 29 else TITHI[t % 15]
    yoga = YOGA[int(rev(sid['Sun'] + sid['Moon']) // (360 / 27))]
    k = int(elong // 6)
    karana = 'किंस्तुघ्न' if k == 0 else (['शकुनि', 'चतुष्पद', 'नाग'][k - 57] if k >= 57 else KARANA_MOVABLE[(k - 1) % 7])
    vaar_day = birth_local - dt.timedelta(days=1) if birth_local.hour < 6 else birth_local  # Vedic day ~ sunrise
    akshar = NAAM_AKSHAR[mn].split()[mpada - 1]
    mds, cur, ads, first, bal = vimshottari(moon, birth_local, today)
    by, bm = int(bal), int(round((bal - int(bal)) * 12))
    if bm == 12:
        by += 1; bm = 0
    details = [
        ('लग्न', f"{RASHI[lag]} {dms(asc % 30)}"),
        ('राशि', RASHI[msign]), ('राशि स्वामी', RASHI_LORD[msign]),
        ('नक्षत्र (चरण)', f"{NAK[mn]} ({mpada})"), ('नक्षत्र स्वामी', P_HI[DASHA_LORDS[mn % 9]]),
        ('तिथि', f"{paksha} {tname}"), ('योग', yoga), ('करण', karana),
        ('वार', VAAR[vaar_day.weekday()]),
        ('वर्ण', VARNA_BY_SIGN[msign]), ('गण', GANA[NAK_GANA[mn]]), ('योनि', NAK_YONI[mn]),
        ('नाड़ी', NADI[NAK_NADI[mn]]), ('नाम अक्षर', akshar),
        ('जन्म दशा शेष', f"{P_HI[first]} – {by} वर्ष {bm} माह"),
        ('अयनांश (लाहिड़ी)', dms(ayan)),
    ]
    return dict(name=name, birth=birth_local, place=place, lat=lat, lon=lon, tz=tz,
                lagna=lag, asc=asc, moon_nak=mn, moon_sign=msign, planets=planets, details=details,
                mds=mds, cur=cur, ads=ads, engine=engine, today=today)


# ------------------------------------------------------------- rendering ----
# North Indian chart geometry on a 300x300 grid
_HOUSE_POS = {1: (150, 72), 2: (75, 26), 3: (26, 75), 4: (72, 150), 5: (26, 225), 6: (75, 274),
              7: (150, 228), 8: (225, 274), 9: (274, 225), 10: (228, 150), 11: (274, 75), 12: (225, 26)}
_SIGN_POS = {1: (150, 132), 2: (75, 62), 3: (60, 79), 4: (132, 154), 5: (60, 229), 6: (75, 246),
             7: (150, 176), 8: (225, 246), 9: (240, 229), 10: (168, 154), 11: (240, 79), 12: (225, 62)}
_ROW_HOUSES = {2, 6, 8, 12}


def chart_svg(title, first_sign, planets, mark_lagna=True, size=330):
    s = size / 300
    L = lambda v: f"{v * s:.1f}"
    parts = [f'<svg viewBox="0 0 {size} {size}" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">',
             f'<rect x="1" y="1" width="{size - 2}" height="{size - 2}" fill="#fffaf0" stroke="#8b1a1a" stroke-width="2"/>',
             f'<line x1="0" y1="0" x2="{size}" y2="{size}" stroke="#8b1a1a" stroke-width="1.3"/>',
             f'<line x1="{size}" y1="0" x2="0" y2="{size}" stroke="#8b1a1a" stroke-width="1.3"/>',
             f'<polygon points="{L(150)},0 {L(300)},{L(150)} {L(150)},{L(300)} 0,{L(150)}" fill="none" stroke="#8b1a1a" stroke-width="1.3"/>']
    by_house = {h: [] for h in range(1, 13)}
    for p in planets:
        h = (p['sign'] - first_sign) % 12 + 1
        by_house[h].append(p['ab'] + ('*' if p['retro'] else ''))
    if mark_lagna:
        by_house[1].insert(0, 'ल')
    for h in range(1, 13):
        sx, sy = _SIGN_POS[h]
        parts.append(f'<text x="{L(sx)}" y="{L(sy)}" class="sn">{(first_sign + h - 1) % 12 + 1}</text>')
        items = by_house[h]
        if not items:
            continue
        cx, cy = _HOUSE_POS[h]
        if h in _ROW_HOUSES:
            step = 26
            x0 = cx - step * (len(items) - 1) / 2
            for i, it in enumerate(items):
                parts.append(f'<text x="{L(x0 + i * step)}" y="{L(cy + 4)}" class="pl">{it}</text>')
        else:
            step = 15 if len(items) > 3 else 17
            y0 = cy - step * (len(items) - 1) / 2
            for i, it in enumerate(items):
                parts.append(f'<text x="{L(cx)}" y="{L(y0 + i * step + 4)}" class="pl">{it}</text>')
    parts.append('</svg>')
    return f'<div class="chart"><div class="ct">{title}</div>{"".join(parts)}</div>'


def fdate(d):
    return d.strftime('%d-%m-%Y')


def render_html(data, brand=''):
    b = data['birth']
    tz = data['tz']
    tzs = f"UTC{'+' if tz >= 0 else '-'}{int(abs(tz)):02d}:{int(round(abs(tz) % 1 * 60)):02d}"
    det_rows = ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in data['details'])
    half = len(data['details']) // 2
    det1 = ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in data['details'][:half])
    det2 = ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in data['details'][half:])
    pl_rows = ''.join(
        f"<tr><td>{p['name']}</td><td>{RASHI[p['sign']]}</td><td>{p['deg']}</td><td>{p['nak']}</td>"
        f"<td>{p['house']}</td><td>{p['status']}</td></tr>" for p in data['planets'])
    lag_row = f"<tr><td><b>लग्न</b></td><td>{RASHI[data['lagna']]}</td><td>{data['details'][0][1].split()[-1]}</td><td>–</td><td>1</td><td></td></tr>"
    today = data['today']
    md_rows = ''.join(
        f"<tr class=\"{'cur' if m[1] <= today < m[2] else ''}\"><td>{P_HI[m[0]]}</td><td>{fdate(max(m[1], b))}</td><td>{fdate(m[2])}</td></tr>"
        for m in data['mds'])
    ad_rows = ''.join(
        f"<tr class=\"{'cur' if a[1] <= today < a[2] else ''}\"><td>{P_HI[data['cur'][0]]} – {P_HI[a[0]]}</td><td>{fdate(a[1])}</td><td>{fdate(a[2])}</td></tr>"
        for a in data['ads'])
    charts = (chart_svg('लग्न कुंडली (D1)', data['lagna'], data['planets'], True)
              + chart_svg('चंद्र कुंडली', data['moon_sign'], data['planets'], False))
    brand_html = f'<div class="brand">{brand}</div>' if brand else ''
    try:
        from phal import render_phal_html, navamsa_sign
        phal_html = render_phal_html(data)
        d9_planets = [dict(p, sign=navamsa_sign(p['lon'])) for p in data['planets']]
        d9 = chart_svg('नवांश कुंडली (D9)', navamsa_sign(data['asc']), d9_planets, True, size=300)
    except ImportError:
        phal_html, d9 = '', ''
    return f"""<!DOCTYPE html><html lang="hi"><head><meta charset="utf-8">
<title>जन्म कुंडली – {data['name']}</title>
<style>
@page {{ size: A4; margin: 12mm; }}
body {{ font-family: 'Noto Sans Devanagari','Poppins','Mangal','Nirmala UI','FreeSans',sans-serif; color:#222; font-size:12.5px; margin:0; }}
.head {{ text-align:center; border-bottom:3px double #8b1a1a; padding-bottom:6px; margin-bottom:10px; }}
.head h1 {{ color:#8b1a1a; margin:0; font-size:26px; }}
.head .om {{ font-size:20px; color:#c25b00; }}
.brand {{ font-weight:600; color:#c25b00; margin-top:2px; }}
.info {{ display:flex; justify-content:space-between; background:#fdf1e1; border:1px solid #e8c9a0; border-radius:6px; padding:8px 12px; margin-bottom:10px; }}
.info b {{ color:#8b1a1a; }}
h2 {{ color:#8b1a1a; font-size:15px; border-left:4px solid #c25b00; padding-left:6px; margin:12px 0 6px; }}
.two {{ display:flex; gap:12px; }}
.two > * {{ flex:1; }}
table {{ border-collapse:collapse; width:100%; }}
th, td {{ border:1px solid #e3c9a8; padding:3px 6px; text-align:left; }}
.kv th {{ background:#fdf1e1; width:42%; font-weight:600; }}
.grid th {{ background:#8b1a1a; color:#fff; font-weight:600; }}
.grid tr:nth-child(even) td {{ background:#fffaf3; }}
tr.cur td {{ background:#ffe3b3 !important; font-weight:700; }}
.charts {{ display:flex; justify-content:space-around; }}
.chart {{ text-align:center; }}
.ct {{ font-weight:700; color:#8b1a1a; margin-bottom:4px; }}
.sn {{ font-size:11px; fill:#c25b00; text-anchor:middle; font-weight:600; }}
.pl {{ font-size:13px; fill:#1a237e; text-anchor:middle; font-weight:700; }}
.note {{ font-size:10.5px; color:#666; margin-top:10px; border-top:1px solid #ddd; padding-top:6px; }}
.pb {{ page-break-before: always; }}
p {{ margin:5px 0; line-height:1.55; }}
b.ar {{ color:#8b1a1a; }}
td.yes {{ color:#1b7a2e; font-weight:700; }} td.no {{ color:#888; }}
.yg td:first-child {{ width:28%; }} .yg td:nth-child(2) {{ width:9%; text-align:center; }}
.pl-list {{ padding-left:18px; margin:4px 0; }} .pl-list li {{ margin:5px 0; line-height:1.5; }}
.gc td {{ font-size:11px; vertical-align:top; }} .gc td:first-child {{ white-space:nowrap; font-weight:600; }}
tr {{ page-break-inside: avoid; }}
</style></head><body>
<div class="head"><div class="om">॥ ॐ श्री गणेशाय नमः ॥</div><h1>जन्म कुंडली</h1>{brand_html}</div>
<div class="info">
 <div><b>नाम:</b> {data['name']}<br><b>जन्म तिथि:</b> {fdate(b)}<br><b>जन्म समय:</b> {b.strftime('%I:%M %p')}</div>
 <div><b>जन्म स्थान:</b> {data['place']}<br><b>अक्षांश/देशांतर:</b> {data['lat']:.2f}°N, {data['lon']:.2f}°E<br><b>समय क्षेत्र:</b> {tzs}</div>
</div>
<h2>मूल विवरण (पंचांग एवं अवकहड़ा)</h2>
<div class="two"><table class="kv">{det1}</table><table class="kv">{det2}</table></div>
<h2>कुंडली चक्र</h2>
<div class="charts">{charts}</div>
<div style="font-size:10.5px;color:#666;text-align:center;margin-top:3px">ल = लग्न, * = वक्री ग्रह, अंक = राशि संख्या (1 मेष … 12 मीन)</div>
<h2 class="pb">ग्रह स्थिति</h2>
<table class="grid"><tr><th>ग्रह</th><th>राशि</th><th>अंश</th><th>नक्षत्र (चरण)</th><th>भाव</th><th>स्थिति</th></tr>{lag_row}{pl_rows}</table>
<h2>विंशोत्तरी दशा</h2>
<div class="two">
 <div><table class="grid"><tr><th>महादशा</th><th>आरंभ</th><th>समाप्ति</th></tr>{md_rows}</table></div>
 <div><table class="grid"><tr><th>अंतर्दशा</th><th>आरंभ</th><th>समाप्ति</th></tr>{ad_rows}</table></div>
</div>
{f'<h2>नवांश कुंडली (विवाह एवं भाग्य)</h2><div class="charts">{d9}</div>' if d9 else ''}
<div class="note">गणना: {data['engine']} • अयनांश: लाहिड़ी • भाव पद्धति: पूर्ण राशि • रंगीन पंक्ति = वर्तमान दशा ({fdate(today)} के अनुसार) •
वार वैदिक परंपरा अनुसार सूर्योदय (लगभग 6 बजे) से माना गया है।</div>
{phal_html}

</body></html>"""


# --------------------------------------------------------------- output ----
def find_chrome():
    for c in ['google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge']:
        p = shutil.which(c)
        if p:
            return p
    for p in [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']:
        if os.path.exists(p):
            return p
    return None


def html_to_pdf(html_path, pdf_path):
    chrome = find_chrome()
    if not chrome:
        return False
    cmd = [chrome, '--headless', '--disable-gpu', '--no-sandbox', '--no-pdf-header-footer',
           f'--print-to-pdf={os.path.abspath(pdf_path)}', 'file://' + os.path.abspath(html_path)]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    return os.path.exists(pdf_path)


def main():
    ap = argparse.ArgumentParser(description='Hindi Kundali PDF generator')
    ap.add_argument('--name', required=True)
    ap.add_argument('--date', required=True, help='YYYY-MM-DD')
    ap.add_argument('--time', required=True, help='HH:MM (24-hour, local time)')
    ap.add_argument('--place', required=True, help='City name (see list) or label when --lat/--lon given')
    ap.add_argument('--lat', type=float); ap.add_argument('--lon', type=float)
    ap.add_argument('--tz', type=float, default=5.5, help='UTC offset in hours (India = 5.5)')
    ap.add_argument('--brand', default='', help='Astrologer name / contact shown on the report')
    ap.add_argument('--out', default='', help='Output file name without extension')
    a = ap.parse_args()

    if a.lat is None or a.lon is None:
        key = a.place.strip().lower()
        if key not in CITIES:
            sys.exit(f"City '{a.place}' not in list. Give --lat and --lon. Known: {', '.join(sorted(CITIES))}")
        a.lat, a.lon = CITIES[key]
    birth = dt.datetime.strptime(f'{a.date} {a.time}', '%Y-%m-%d %H:%M')
    data = build_data(a.name, birth, a.tz, a.lat, a.lon, a.place)
    out = a.out or f"Kundali_{a.name.replace(' ', '_')}"
    with open(out + '.html', 'w', encoding='utf-8') as f:
        f.write(render_html(data, a.brand))
    if html_to_pdf(out + '.html', out + '.pdf'):
        print(f'PDF ready: {out}.pdf')
    else:
        print(f'HTML ready: {out}.html (Chrome not found - open it and Print -> Save as PDF)')


if __name__ == '__main__':
    main()
