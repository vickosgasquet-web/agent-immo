import io

from PIL import Image

from agent.veille.photos import og_image, vignette


def test_og_image_et_vignette():
    assert og_image('<meta property="og:image" content="https://x/a.jpg?a=1&amp;b=2">') == "https://x/a.jpg?a=1&b=2"
    buf = io.BytesIO()
    Image.new("RGB", (1200, 800), "red").save(buf, "PNG")
    im = Image.open(io.BytesIO(vignette(buf.getvalue())))
    assert im.size == (360, 240) and im.format == "JPEG"
