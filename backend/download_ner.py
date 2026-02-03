import urllib.request
import sys

url = "https://huggingface.co/opennyaiorg/en_legal_ner_trf/resolve/main/en_legal_ner_trf-any-py3-none-any.whl"
output = "en_legal_ner_trf.whl"

print(f"Downloading from {url}...")
try:
    urllib.request.urlretrieve(url, output)
    print(f"✓ Downloaded to {output}")
    print(f"\nNow install with: pip install {output}")
except Exception as e:
    print(f"✗ Download failed: {e}")
    sys.exit(1)
