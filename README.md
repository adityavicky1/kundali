# Hindi Kundali Website

Files:
- `app.py` – the Streamlit website (form → preview → PDF download)
- `kundali_tool.py` – calculation + report engine (also works from command line)
- `phal.py` – Hindi bhavishyafal: yogas/doshas, planet results, dasha & gochar phal, upay
- `requirements.txt` – Python packages
- `packages.txt` – system packages for Streamlit Cloud (Chromium for PDF, Hindi font)
- `Dockerfile` – for Render / any Docker host

## Run on your computer
```
pip install -r requirements.txt
streamlit run app.py
```
Opens at http://localhost:8501. PDF download needs Google Chrome installed.

## Deploy free on Streamlit Community Cloud
1. Create a new GitHub repo (e.g. `kundali-web`) and upload all these files to the root.
2. Go to share.streamlit.io → New app → choose the repo → main file `app.py` → Deploy.
3. `packages.txt` installs Chromium automatically, so the PDF button works.
4. Optional: in app Settings → Secrets add `BRAND = "Pt. Sharma Jyotish | 98XXXXXXXX"`
   to pre-fill the astrologer's name on every report.

## Deploy on Render
New → Web Service → connect the repo → Runtime: **Docker** → Free plan → Create.
(Optional env var `BRAND`.)

## Notes
- If `pyswisseph` fails to install, remove it from requirements.txt – the app
  falls back to its built-in calculation automatically.
- For a city not in the list, choose "अन्य स्थान" and enter latitude/longitude
  (get them from Google Maps: long-press the place).
