import os
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'v3'))
os.environ['HOSPITAL_DATA_PATH'] = str(root / 'v3/data/hospitals.json')
os.environ['MEDIA_BASE_URL'] = 'https://first-responder.products.chandanmhj.in/media'
os.environ['ALLOWED_ORIGINS'] = 'https://first-responder.products.chandanmhj.in,https://final-first-responder.netlify.app'
from main import app
