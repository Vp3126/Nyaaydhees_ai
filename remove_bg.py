import sys
import subprocess

try:
    from rembg import remove
    from PIL import Image
    import onnxruntime
    print("Dependencies found.")
except ImportError as e:
    print(f"Missing dependency: {e}")
    sys.exit(1)

input_path = "C:/Users/alokv/.gemini/antigravity/brain/3d12d18e-3d9f-468d-87ad-3196255446a7/uploaded_image_1766587559106.jpg"
output_path = "d:/class/coding/Law/New folder/case-harmony/public/hero-scales.png"

print(f"Processing {input_path} -> {output_path}")

try:
    inp = Image.open(input_path)
    output = remove(inp)
    output.save(output_path)
    print("Success!")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
