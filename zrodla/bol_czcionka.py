"""Czcionka axon:bol: czerwony, pulsujący ekran bólu z AxonItems (PainOverlay), patrz files().

Dopisuje ją dodaj_shadery.py (CI) i gen_axonguns.py (pełna przebudowa).
"""
import json


BOL_STOPNIE = 8   # ile stopni siły bólu niosą znaki czcionki axon:bol


def files():
    """Ból (AxonItems PainOverlay): znaki \ue110-\ue117 czcionki axon:bol, tytuł jak przy flashbangu.

    Glif 4 × 2 px, prawie cały przezroczysty: w każdym rogu piksel z alfą 240 + stopień, a obok niego 238.
    Shader rendertype_text (axonFlashVertex, axonPain) rozciąga go na cały ekran i rysuje czerwoną,
    pulsującą winietę. Bez shaderów widać tylko kilka ciemnych pikseli na środku ekranu.
    """
    import io
    from PIL import Image
    img = Image.new('RGBA', (4 * BOL_STOPNIE, 2), (0, 0, 0, 0))
    for k in range(BOL_STOPNIE):
        for y in (0, 1):
            img.putpixel((4 * k, y), (0, 0, 0, 240 + k))
            img.putpixel((4 * k + 1, y), (0, 0, 0, 238))
            img.putpixel((4 * k + 2, y), (0, 0, 0, 238))
            img.putpixel((4 * k + 3, y), (0, 0, 0, 240 + k))
    buf = io.BytesIO()
    img.save(buf, 'PNG')
    znaki = ''.join(chr(0xe110 + k) for k in range(BOL_STOPNIE))
    return {
        'assets/axon/textures/font/bol.png': buf.getvalue(),
        'assets/axon/font/bol.json': (json.dumps({'providers': [
            {'type': 'bitmap', 'file': 'axon:font/bol.png', 'ascent': 1, 'height': 2, 'chars': [znaki]}]},
            indent=1) + '\n').encode(),
    }
