"""Draw demo.png and hide a short placeholder story in demo_secret.png."""

from PIL import Image, ImageDraw

from findstory import StoryError, hide_story

PASSWORD = "mountain123"
STORY = "Once upon a time, a small bird hid a story in the mountains. नमस्ते! 🏔️"


def draw_picture(path):
    image = Image.new("RGB", (480, 320))
    draw = ImageDraw.Draw(image)
    for y in range(320):  # the sky gets lighter towards the bottom
        draw.line([(0, y), (480, y)], fill=(90 + y // 3, 150 + y // 4, 230))
    draw.ellipse([370, 40, 430, 100], fill=(255, 220, 100))
    draw.polygon([(0, 320), (150, 110), (300, 320)], fill=(90, 105, 140))
    draw.polygon([(180, 320), (330, 150), (480, 320)], fill=(65, 80, 115))
    draw.polygon([(150, 110), (121, 150), (179, 150)], fill="white")
    image.save(path)


if __name__ == "__main__":
    draw_picture("demo.png")
    try:
        print("Saved:", hide_story("demo.png", STORY, PASSWORD, "demo_secret.png"))
    except StoryError as error:
        print("Sorry:", error)
