AXON Shaders (Iris) - własne shadery serwera AXON, napisane od zera.
Dla graczy serwera AXON, za darmo. Nie wolno ich sprzedawać.

Instalacja: Iris (Fabric) na Minecraft 1.21-1.21.11. Wrzuć zip do folderu .minecraft/shaderpacks,
w grze: Opcje > Ustawienia wideo > Pakiety shaderów > AXON Shaders. Paczka zasobów AXON zostaje włączona.

Profile w menu: Low (najwięcej FPS), Medium (zalecany), High.

Co jest w środku:
- miękkie cienie słońca i księżyca, falujące rośliny i liście (także w cieniach),
- woda z falami, odbiciami nieba i otoczenia, rozbłyskiem słońca,
- niebo z ciepłym zachodem, chmury, gwiazdy, fazy Księżyca, mgła (gęstsza w deszczu, nisko rano i wieczorem),
- żółta, nostalgiczna flara słońca, promienie słońca, poświata (bloom), winieta, ziarno,
- zaokrąglone krawędzie bloków (tylko światłem, kształt bez zmian) i cień w narożnikach,
- ciemne noce, w których lampy, pochodnie i światło z ręki naprawdę coś dają,
- efekt małego życia (wyblakły obraz, pulsujące czerwone brzegi) i błysk przy trafieniu,
- czerwone niebo podczas rajdu (sygnał z AxonScoreboard 1.9.1+).

Profil AXON (efekty specjalne, wydajność zbliżona do Ultra):
- światło wolumetryczne z mapy cieni (snopy między drzewami, w mgle, z otworów jaskiń) zamiast promieni z ekranu,
- cienie chmur na ziemi, światło w chmurach (cień własny, srebrne brzegi), zorza w niektóre pogodne noce,
  spadające gwiazdy, tęcza po deszczu, różowy pas zmierzchu i halo księżyca,
- lepsza woda: głębia i kolor, piana przy brzegu, załamanie, iskry słońca; liście świecą pod słońce, pochodnie migoczą,
- cząsteczki 3D w powietrzu (kurz z wiatrem, świetliki, żar w Netherze i na pustyni, lodowy pył, zawiesina pod wodą),
  krople na ekranie w deszczu i po wyjściu z wody, drgające gorące powietrze, błysk pioruna, ogień/szron/fale na ekranie,
- cienie 3072 / 160 bloków z 16 próbkami, SSAO i odbicia na poziomie High, żeby zmieścić się w budżecie Ultra.

Optymalizacje (wszystkie profile): mgła liczy kolor nieba bez chmur i pomija piksele bez mgły, miękkie cienie
kończą po 6 próbkach w pełnym słońcu i w pełnym cieniu, promienie słońca liczą się tylko w pobliżu słońca,
flara sprawdza 9 zamiast 25 próbek.

Zgodność z paczką AXON:
- napisy, minimapa, kompas, /mapa, okna AxonOverlay/AxonItems, menu AxonGuns są rysowane logiką
  shaderów paczki (rendertype_text) na osobnej warstwie (colortex7), nakładanej w final bez efektów,
- przy otwartym pełnym oknie AXON (pora dnia 12000-12140) świat nie jest rysowany, widać tylko okno;
  ikonki przedmiotów okien (warsztat, panel, menu akcesoriów: ItemDisplay z jasnością 13/2, 13/3, 13/4) są
  ustawiane logiką paczki (axon_gs_item.glsl) i rysowane na warstwie okna.

Sygnał rajdu: serwer (AxonScoreboard 1.9.2+, opcja shadery.czerwone-niebo-rajdu) przesuwa czas gracza o 80 000 dni;
pora dnia i faza Księżyca się nie zmieniają.
Shader widzi worldDay >= 80000. Opcja "Czerwone niebo rajdu: Zawsze (test)" pokazuje efekt bez rajdu.

Budowanie (po zmianie shaderów napisów w paczce):
  python3 shadery-iris/buduj_axon_shaders.py shadery-iris/AXON-Shaders zrodla/shadery AXON-Shaders.zip
