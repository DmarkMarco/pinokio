from PIL import Image, ImageDraw, ImageFont
import os

# Use cena02 (Leo and Lila waving) as base for the end card
base = Image.open("/home/user/pinokio/video_giragirakids/cenas/cena02.jpg").convert("RGBA")
W, H = base.size  # expected 16:9

overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

# Top banner - semi-transparent
draw.rounded_rectangle([0, 0, W, 130], radius=0, fill=(255, 140, 66, 210))
# Bottom banner - semi-transparent
draw.rounded_rectangle([0, H-140, W, H], radius=0, fill=(255, 140, 66, 210))

# Try to load a bold font
def get_font(size):
    for path in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

font_big = get_font(64)
font_med = get_font(36)

# Top text
top_text = "GIRA GIRA KIDS"
bbox = draw.textbbox((0,0), top_text, font=font_big)
tw = bbox[2]-bbox[0]
draw.text(((W-tw)//2, 30), top_text, fill=(255,255,255,255), font=font_big)

# Bottom text
bottom_text = "INSCREVA-SE  •  DEIXE O LIKE  •  TCHAU, TURMINHA!"
bbox2 = draw.textbbox((0,0), bottom_text, font=font_med)
tw2 = bbox2[2]-bbox2[0]
draw.text(((W-tw2)//2, H-95), bottom_text, fill=(255,255,255,255), font=font_med)

# Add some decorative stars
star_positions = [(100,200),(W-100,220),(200,H-250),(W-200,H-240),(W//2,160)]
for (sx,sy) in star_positions:
    draw.regular_polygon((sx,sy,22), n_sides=5, rotation=0, fill=(255,230,80,230))

result = Image.alpha_composite(base, overlay).convert("RGB")
result.save("/home/user/pinokio/video_giragirakids/cenas/cena11.jpg", quality=92)
print("End card saved:", result.size)
