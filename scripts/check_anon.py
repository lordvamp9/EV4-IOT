"""Checks that public Firestore reads do not expose device telemetry."""
import json
import os
import urllib.error
import urllib.request

with open(os.environ["GOOGLE_APPLICATION_CREDENTIALS"], encoding="utf-8") as source:
    project = json.load(source)["project_id"]
url = (f"https://firestore.googleapis.com/v1/projects/{project}/databases/"
       "(default)/documents/telemetria/ESP32_AGRO_01")
try:
    with urllib.request.urlopen(url, timeout=10) as response:
        print(f"anonymous_http={response.status}")
except urllib.error.HTTPError as error:
    print(f"anonymous_http={error.code}")
