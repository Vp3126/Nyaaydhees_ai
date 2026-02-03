from PIL import Image
input_path = "C:/Users/alokv/.gemini/antigravity/brain/3d12d18e-3d9f-468d-87ad-3196255446a7/uploaded_image_1766587559106.jpg"
output_path = "d:/class/coding/Law/New folder/case-harmony/public/hero-scales.png"

img = Image.open(input_path)
img.save(output_path, "PNG")
print("Converted to PNG (Background retained).")
