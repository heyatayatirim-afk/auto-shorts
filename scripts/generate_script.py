import json
import os
from anthropic import Anthropic

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
topic = os.environ.get("VIDEO_TOPIC", "Maliyyə və investisiya üzrə həftəlik analiz")

prompt = f"""
Mövzu: "{topic}"
YouTube Shorts üçün təxminən 40 saniyəlik, aydın, faktlara əsaslanan Azərbaycan dilində ssenari hazırla.
Yalnız etibarlı və təsdiqlənmiş rəqəmlərdən istifadə et; dəqiq olmayan tarixi və ya maliyyə rəqəmi uydurma.

Cavabı yalnız aşağıdakı JSON formatında qaytar:
{{
  "title": "Qısa və cəlbedici başlıq (#Shorts daxil)",
  "description": "Video təsviri",
  "tags": ["shorts", "maliyyə", "analiz"],
  "scenes": [
    {{
      "narration": "Səsləndiriləcək cümlə",
      "headline": "Ekranda görünəcək əsas sözlər",
      "stat_callout": "Qısa rəqəm və ya vurğu"
    }}
  ]
}}
"""

response = client.messages.create(
    model="claude-sonnet-4-5",
    max_tokens=1500,
    messages=[{"role": "user", "content": prompt}],
)

raw_text = response.content[0].text.strip()
if raw_text.startswith("```"):
    raw_text = raw_text.strip("`").replace("json", "", 1).strip()

os.makedirs("output", exist_ok=True)
with open("output/script.json", "w", encoding="utf-8") as f:
    json.dump(json.loads(raw_text), f, ensure_ascii=False, indent=2)
