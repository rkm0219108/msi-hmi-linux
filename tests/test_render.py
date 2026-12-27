import io
import os

from PIL import Image
from test_hwmon import sample

from hmid import hwmon
from hmid.render import Renderer


def size(png):
    im = Image.open(io.BytesIO(png))
    return im.size, im.mode


def test_stats_page():
    r = Renderer(2)
    assert size(r.stats(sample())) == ((480, 800), "RGBA")
    assert size(r.stats(sample(gpu=None, game=None, cpu_load=None, cpu_temp=None))) == ((480, 800), "RGBA")


def test_multi_pages():
    r = Renderer(1)
    for names in (hwmon.MULTI_DEFAULT, ["cpu_load", "ram_used"], list(hwmon.SENSORS)[:12]):
        assert size(r.multi(sample(), names, 0, 2))[0] == (480, 800)


def test_multi_local_ip(monkeypatch):
    import hmid.render.pages as pages

    monkeypatch.setattr(pages, "local_ip", lambda: "192.168.1.50")
    assert size(Renderer(2).multi(sample(), ["cpu_load", "ram_used"]))[0] == (480, 800)
    monkeypatch.setattr(pages, "local_ip", lambda: None)      # offline: a dash
    assert size(Renderer(2).multi(sample(), ["cpu_load", "ram_used"]))[0] == (480, 800)


def test_fonts_per_character_class():
    from hmid.render import draw as D
    assert D.has_cjk("溫度") and not D.has_cjk("CPU")
    mono = "/usr/share/fonts/truetype/ubuntu/UbuntuMono[wght].ttf"
    if os.path.exists(mono):
        assert "Ubuntu Mono" in D.font(20, True, "CPU").getname()[0]
    zhuque = (os.path.expanduser("~/.local/share/fonts/ZhuqueFangsong.ttf"),
              "/usr/share/fonts/opentype/zhuque/ZhuqueFangsong.ttf")
    if any(os.path.exists(p) for p in zhuque):
        assert "Fangsong" in D.font(20, True, "溫度").getname()[0]


def test_game_card_changes_page():
    r = Renderer(2)
    assert r.stats(sample()) != r.stats(sample(game=None))
