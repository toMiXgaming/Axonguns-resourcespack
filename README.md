# QualityArmory texturepack (AXON)

Paczka zasobów do QualityArmory na Paper 1.21.4, działa na klientach od 1.21 do 1.21.11. To kopia domyślnej paczki `QualityArmory-21.zip` (QualityGuns 2.1.9) z autorskimi, szczegółowymi modelami broni. Reszta broni, dźwięki i numery modeli są bez zmian.

| Broń | Przedmiot | custom_model_data | Model w paczce |
|---|---|---|---|
| AK47 | crossbow | 4 | `qualityarmory:gun/ak47` |
| Remington 870 | crossbow | 7 | `qualityarmory:gun/remmington` |
| M4A1-S | crossbow | 25 | `qualityarmory:gun/m4a1s` |
| Makarov PM | crossbow | 53 | `qualityarmory:gun/makarov` |
| AWP | crossbow | 20 | `qualityarmory:gun/awp` |
| MAC-10 | crossbow | 48 | `qualityarmory:gun/mac10` |
| M16A2 | crossbow | 6 | `qualityarmory:gun/m16` |
| SKS-45 | crossbow | 51 | `qualityarmory:gun/sks` |
| Desert Eagle .50 AE | crossbow | 78 | `qualityarmory:gun/deagle` |
| SW1911 (Colt 1911) | crossbow | 11 | `qualityarmory:gun/sw1911` |
| P30 | crossbow | 1 | `qualityarmory:gun/p30` |
| MP5 | crossbow | 3 | `qualityarmory:gun/mp5` |
| Uzi | crossbow | 49 | `qualityarmory:gun/uzi` |
| SG 553 | crossbow | 27 | `qualityarmory:gun/sg553` |
| FAMAS F1 | crossbow | 64 | `qualityarmory:gun/famas` |
| Dragunov SVD | crossbow | 16 | `qualityarmory:gun/dragunov` |
| Kar98k | crossbow | 60 | `qualityarmory:gun/kar98k` |
| SPAS-12 | crossbow | 17 | `qualityarmory:gun/spas` |
| AS Val | crossbow | 58 | `qualityarmory:gun/asval` |
| PPSh-41 | crossbow | 54 | `qualityarmory:gun/ppsh41` |
| RPG-7 | crossbow | 9 | `qualityarmory:gun/rpg` |
| Glock 17 | crossbow | 86 (nowy, QA nie ma tej broni) | `qualityarmory:gun/glock` |
| Samopał | crossbow | 87 (tylko AxonGuns) | `qualityarmory:gun/samopal` |
| Rurówka | crossbow | 88 (tylko AxonGuns) | `qualityarmory:gun/ruroowka` |
| Muszkiet | crossbow | 89 (tylko AxonGuns) | `qualityarmory:gun/muszkiet` |
| Rewolwer | crossbow | 90 (tylko AxonGuns) | `qualityarmory:gun/rewolwer` |
| Dubeltówka | crossbow | 91 (tylko AxonGuns) | `qualityarmory:gun/dubeltowka` |

Tanie bronie AxonGuns (87–91: trzy domowe na Stół T0 i dwie na T1) są w `gen.py` (`TANIE`), bez skinów; transformacje biorą od Makarova, Remingtona i Kar98k (`display_qa.json`). Dopisanie do gotowych zipów: `zrodla/dodaj_bronie_tanie.py`, potem `zrodla/gen_axonguns.py` na każdym zipie.

Cztery ostatnie bronie (AS Val, PPSh-41, RPG-7, Glock) mają też po 7 skinów premium (numery 281–317, tabela niżej). Glock ma w paczce numer 86 (wolny, oryginalne numery QA kończą się na 85), więc w configu QualityArmory trzeba ustawić mu `id: 86` i materiał CROSSBOW. Dopisanie do gotowych zipów: `zrodla/dodaj_bronie_4.py`, pełna przebudowa `build_pack.py` też je uwzględnia.

Zmienione pliki względem oryginału:
- `assets/qualityarmory/models/gun/<broń>.json` – nowe modele (AK 271 elementów, M4 230, Remington 159, Makarov 89, AWP 276, MAC-10 124, M16 209, SKS 172, Desert Eagle 119, SW1911 111, P30 95, MP5 145, Uzi 132, SG 553 166, FAMAS 171, Dragunov 280, Kar98k 150, SPAS-12 168, AS Val 219, PPSh-41 198, RPG-7 227, Glock 99). Szczegóły dokładane przez `zrodla/detail.py`: nacięcia zamków, żebra magazynków i chwytów, zęby szyn, śruby, nity, otwory wentylacyjne i wyrzutu, pierścienie na lufach. Bez nazw broni na modelach (zostaje samo „AXON”).
- `assets/qualityarmory/textures/axon/<broń>.png` – tekstury 256×256 (małe bronie mają gęstsze teksele).
- `assets/minecraft/atlases/blocks.json` – dodane źródło `axon/` (bez tego tekstury byłyby fioletowo-czarne).
- `pack.mcmeta` – opis zaczyna się od „AXON”, żeby w grze było widać, która paczka jest wczytana; formaty 34–75 i nakładki (overlays) dla starszych wersji.

## Budowanie i sprawdzanie paczki

Paczkę buduje się zawsze pełnym `zrodla/build_pack.py` (po uruchomieniu generatorów `gen*.py`, które zapisują do `zrodla/build/`), a potem `zrodla/buduj_1_21_11.py`. Skrypty `dodaj_*.py` łatają gotowy zip i nie przywracają niczego, co wcześniejsza przebudowa zgubiła, więc nie używaj ich do wydawania paczki. Oba skrypty budujące kończą się `zrodla/sprawdz_paczke.py`, który zgłasza błąd, gdy brakuje modelu, tekstury, skina albo numeru broni na kuszy. Zip można sprawdzić ręcznie: `python3 zrodla/sprawdz_paczke.py plik.zip`. Sprawdza też atlasy 1.21.9+: model zwykłego bloku (beczka, piec, stół, ognisko) może używać tylko tekstur z `block/`, a definicja przedmiotu tylko jednego atlasu (`block/` albo `item/`); inaczej klient pisze „Rejecting block model” / „Multiple atlases used in model”, a blok jest fioletowo-czarny. Naprawia to `zrodla/atlas_bloku.py` (kopie tekstur w `block/vanilla/`), wołany z `build_pack.py` i `buduj_1_21_11.py`.

Szpary w modelach pieca, beczek i stołu: te modele nie wypełniają całej kostki, więc przez szparę bywa widać jasnoniebieskie niebo jako cienkie obwódki. Próba zasłonięcia ich płaszczyznami na granicach kostki (`axon_wnetrze`) dawała czarną kostkę wokół beczki i warsztatu, bo klient rysuje te płaszczyzny też od zewnątrz. `zrodla/wnetrze_bloku.py` teraz tylko usuwa takie płaszczyzny z modeli; wołają go `build_pack.py` i `buduj_1_21_11.py`.

Prześwitujące beczki (blok `barrel`): gra uznaje beczkę za pełny, nieprzezroczysty blok i nie rysuje ścian sąsiadów, które do niej przylegają. Okrągły model nie wypełniał narożników kostki, więc przez nie było widać pustkę (niebo, jaskinie, wnętrze świata), zwłaszcza w stosach i rzędach beczek w strukturach. Od teraz `barrel` i `barrel_open` to zwykła kostka (`cube_bottom_top`, jak w vanilli) z teksturami będącymi rzutem okrągłej beczki z boku, z góry i z dołu (`axon:block/vanilla/poj_beczka[_otwarta]_{bok,gora,dol}`). Robi to `zrodla/beczka_blok.py` (wołany z `gen_pojemniki.pliki()`; sam z siebie łata trzy zipy i `modele/axoncore`). Okrągłe modele `axon:beczka*` dla pojemników AXON-Structure się nie zmieniają, bo wyświetlacz przedmiotu nie chowa ścian sąsiadów. Podgląd: `podglady/beczka-blok.png`. Piec ma ten sam problem, ale nie był ruszany.

Stanowiska i inne przedmioty z Axon-items mogą być w świecie przedmiotem `minecraft:barrier` z `custom_model_data` = `abs(hashCode("axon:<nazwa>")) % 100000 + 1` (np. `axon:warsztat_t3` to 93667), a nie komponentem `item_model`. `zrodla/dodaj_barrier.py` dopisuje do zipów `assets/minecraft/items/barrier.json` z tymi numerami dla każdego `axon:<nazwa>` (woła go `buduj_1_21_11.py`); bez tego taki warsztat był fioletowo-czarną kostką.

## Usunięta broń QualityArmory

`zrodla/usun_qa.py` wyrzuca z paczki broń QA, której AxonGuns nie używa (m.in. minigun, miecze świetlne, granaty QA): modele, warianty celowania i tekstury. Numery na kuszy zostają i pokazują zwykłą kuszę. Żeby przywrócić którąś broń, trzeba dopisać jej numer do `ZOSTAJA` w tym skrypcie i przebudować paczkę przez `build_pack.py`.

## Bronie AxonGuns: poza i celowanie (`axon:bron`)

Plugin AxonGuns daje broni `item_model` = `axon:bron` i `custom_model_data` = numer broni z QA + 10000 (QA nie bierze jej wtedy za swoją). `assets/axon/items/bron.json` wybiera model:
- bez klawisza: model broni z QA (ustawiony pod naładowaną kuszę, więc postać trzyma broń oburącz),
- Shift, a przy fladze 0 (sterowanie `lpm`) także PPM: wariant `axon:bron/cel/<broń>`, czyli widok przez przyrządy z QA (`firstperson_lefthand`) przeliczony do prawej ręki z naładowaną kuszą. Klient przełącza go od razu (`keybind_down`), bez czekania na serwer,
- flaga 1 (sterowanie `uzywanie`, broń nie jest kuszą): warianty `biodro_u` i `cel_u` z poprawką na brak przesunięcia kuszy w pierwszej osobie i broń obróconą pod zwykłą pozę ręki w trzeciej.

Warianty to małe modele z `parent` = model broni i samym `display`. Generuje je `zrodla/gen_axonguns.py` dla każdej broni `qualityarmory:gun/*` z `crossbow.json` (wołany z `build_pack.py` i `buduj_1_21_11.py`; sam z siebie łata podane zipy). Na 1.21–1.21.3 jest tylko model biodra (nakładka `axon_1_21_0`). Podgląd: `zrodla/preview_axonguns.py`, `podglady/axonguns-poza-celowanie.png`.

### Dodatki i widok przez celownik

Dodatki na broni (`zrodla/gen_dodatki.py`) włącza flaga `custom_model_data` od 2, w kolejności `Attachment.LOOKS` z AxonGuns: tłumik, kompensator, chwyt, latarka, luneta, kolimator, (laser, usunięty, flaga zostaje wolna), dwójnóg, powiększony magazynek, kolba, przedłużona lufa, celownik holograficzny, chwyt kątowy, szybki magazynek (pętla pod magazynkiem).

Przy celowaniu (`zrodla/celowniki.py`) celowniki nie są już modelem na broni, tylko płaską nakładką tuż przed okiem, zawsze na środku ekranu:
- luneta (flaga lunety, a w AWP i Dragunovie zawsze): jedna płaska karta 2:1 z teksturą 1536×768 rysowaną w `zrodla/okular.py` (gruby gumowy okular z bliska z cieniem, korpus lunety z nitami, bez pokręteł, okno ze szkłem przyciemnionym przy brzegu, odblask, siatka mil-dot z grubymi ramionami i czerwonym punktem). Poza rysunkiem tekstura jest przezroczysta, więc dookoła widać świat; broni wtedy nie widać. Zastępuje dawną rurę AWP, przez którą było widać tylko mały kwadrat,
- kolimator i holo: bez nakładki. Przy celowaniu widać ich klockowy model 3D na broni (te same materiały i styl co broń, szerokość nie większa niż broń w tym miejscu, najwyżej 0,5). Model do celowania jest ściśnięty w pionie, bo display broni rozciąga go w widoku, a cała broń jest przesunięta tak, żeby kropka wypadła na środku ekranu (warianty `cel_opt` i `cel_u_opt`). Przy tym broń jest też przysunięta do oka wzdłuż osi widoku, tak że tył celownika jest 0,08 bloku przed kamerą (`Z_TYL_OPTYKI`), ale najwyżej 3,2 raza bliżej niż bez przesunięcia (`MAKS_ZBLIZENIE`, żeby małe pistolety nie zasłaniały ekranu). Kropka obu celowników jest na tej samej wysokości nad podstawą (`OPT_V`), holo ma dodatkowo pierścień wokół kropki.
- krzyżyk przy celowaniu: shader GUI `position_tex_color` (zrodla/shadery i shadery_1_21_11) nie rysuje krzyżyka, gdy reszta `GameTime` × 24000 jest w oknie 13000–13140 (`AXON_AIM_TIME`). To okno ustawia AxonGuns (`AimHudSignal`) celującemu graczowi; hotbar zostaje.

Z założonym celownikiem (kolimator, holo, luneta) broń ma wariant bez muszki i szczerbinki (`axon:bron/<wariant>_bez/<broń>`, elementy `fs_*`, `fsb_*`, `rs_*`, `buis_*` bez podstaw), więc nie widać dwóch celowników naraz.

Przedmiot w pierwszej osobie ma stały FOV 70, więc nakładka zajmuje zawsze to samo miejsce, a przybliżenie robi plugin. Podgląd: `podglady/celowniki.png`, `podglady/dodatki-nowe.png`.

## Stopnie zużycia broni

Każda bazowa broń (bez skinów premium) ma cztery wyglądy zależne od stanu z AxonItems (`axonitems:condition` / `max_condition`): powyżej 75% jak nowa, potem rysy i brud, plamy rdzy i wytarty lakier, a poniżej 25% rdzawe płaty, goła stal i wyblakłe drewno. `gen.py` zapisuje tekstury `build/<broń>_z1..z3.png` (stopień 0 to zwykła tekstura), a `gen_axonguns.py` wybiera je w `axon:bron` przez `range_dispatch` na drugim floacie `custom_model_data` (warianty `axon:bron/<wariant>/<broń>_zN`). AxonGuns wpisuje ten float przy wyjęciu broni (`GunItems.wearLevel`), więc wygląd zmienia się po schowaniu i ponownym wyjęciu. Bez drugiego floata broń wygląda jak nowa. Dopisanie do gotowych zipów: `zrodla/dodaj_zuzycie.py`.

## Wersje Minecrafta (1.21–1.21.11)

Jedna paczka działa na wszystkich wersjach 1.21.x. `pack.mcmeta` deklaruje formaty 34–75 w obu zapisach (stary `pack_format` + `supported_formats` i nowy `min_format`/`max_format` od 1.21.9), a różnice między wersjami załatwiają nakładki (`overlays`), które gra wczytuje tylko na pasujących wersjach:

| Katalog w zipie | Wersje | Co zawiera |
|---|---|---|
| `axon_1_21_0/` | 1.21–1.21.3 | Te wersje nie czytają `assets/*/items/`, więc wszystkie numery `custom_model_data` (bronie, skiny, amunicja, czapki, pojazdy, reaktor) są tam jeszcze raz jako stare `overrides` w `models/item/*.json`, a modele z `assets/axon/items/` mają odpowiedniki w `models/item/` dla komponentu `item_model` (1.21.2–1.21.3). |
| `axon_shadery/` | 1.21.2–1.21.5 | Shadery AxonMap. |
| `axon_shadery_1_21_0/` | 1.21–1.21.1 | Te same shadery w zapisie sprzed 1.21.2 (nazwy bez `minecraft:`). |
| `axon_shadery_1_21_11/` | 1.21.11 (format 75) | Te same shadery w formacie 1.21.11 (z `zrodla/shadery_1_21_11/`). Bez tego warsztat, skrzynie i mapa na 1.21.11 wiszą jako zwykłe mapy w ramkach dookoła gracza zamiast pełnego ekranu. |

**Sodium:** nakładka `axon_shadery_1_21_11` ma `terrain.vsh` (zamrożony świat przy otwartym oknie, `axon_freeze.glsl`). Sodium rysuje bloki własnym shaderem, więc ten plik u niego nic nie robi, a AxonItems (`ClientView.canFreeze`) i tak nie zamraża świata klientom z modami. Żeby Sodium nie pokazywał czerwonego komunikatu „incompatible with Sodium”, `pack.mcmeta` ma `"sodium": {"ignored_shaders": ["terrain.vsh"]}`. Nie dodawaj innych shaderów terenu (`rendertype_solid/cutout/translucent/tripwire`, `terrain.fsh`) ani `fog.glsl`/`light.glsl`, bo Sodium znowu zgłosi paczkę.

**`invariant gl_Position`:** każdy nasz `.vsh` ma `invariant gl_Position;`. Duży `rendertype_text.vsh` sterownik kompiluje inaczej niż `entity.vsh`, więc pozycja litery na tabliczce i deski różniła się o ułamek i z daleka napisy (tabliczki, dymki NPC) przeplatały się z deską i były rozmyte (potwierdzone u gracza z Sodium/Iris na 1.21.11). Nowy `.vsh` też musi mieć tę linię.

Od 1.21.6 shadery mają inny format. Na 1.21.11 dodaje je nakładka `axon_shadery_1_21_11`, na 1.21.6–1.21.8 `axon_shadery_1_21_6`, a na 1.21.9–1.21.10 `axon_shadery_1_21_9`. Dwie starsze powstają z shaderów 1.21.11 skryptem `zrodla/shadery_starsze.py <katalog z jarami klienta>`: po każdej zmianie w `zrodla/shadery_1_21_11/` uruchom go i przebuduj zipy. Wszystkie trzy kompilują się i linkują z shaderami vanilli (glslangValidator), ale w grze 1.21.6–1.21.10 nie były sprawdzone. Na 1.21–1.21.1 nie ma komponentu `item_model`, więc rekwizyty AXON-Structure (zrzut, meble, auta) wyświetlają się tylko od 1.21.2; bronie, skiny i reaktor działają wszędzie.

Paczka była wczytana w prawdziwym kliencie 1.21.1, 1.21.3, 1.21.5 i 1.21.11 (bez błędów modeli i shaderów; na 1.21.1 i 1.21.3 sprawdzone, że nakładka z `overrides` się wczytuje). `QualityArmory-21-axon-1.21.11.zip` to teraz kopia tej samej paczki, zostawiona, żeby stare linki działały.

## Osobna paczka na 1.21.11 (`QualityArmory-21-axon-1.21.11-shadery.zip`)

Domyślna paczka (`QualityArmory-21-axon.zip`) ma shadery AxonMap w starym formacie (1.21.4: `fog_distance`, `linear_fog`, własne `uniform FogColor`). Klient 1.21.11 ich nie skompiluje (`undefined variable "fog_distance"`, `declaration of "FogColor" conflicts`) i odrzuca całą paczkę. Do tego jej `pack.mcmeta` z `pack_format` 46 bez `supported_formats` jest na 1.21.11 odrzucany.

`QualityArmory-21-axon-1.21.11-shadery.zip` to ta sama zawartość co domyślna paczka, tylko:
- shadery z `zrodla/shadery_1_21_11/` zamiast tych z `zrodla/shadery/`: ta sama logika (mapa na cały ekran, kursor, sprity i zegar klienta z #29, chowanie HUD i wskaźnika cooldownu), zmienione tylko nagłówki na format 1.21.11 (bloki `DynamicTransforms`/`Projection`/`Globals` zamiast pojedynczych uniformów, `fog_spherical_distance`/`fog_cylindrical_distance` i `apply_fog` zamiast `fog_distance`/`linear_fog`), bez plików `.json`,
- `pack.mcmeta` z `min_format`/`max_format` = 75 (tylko 1.21.11).

Od teraz te same shadery są też w domyślnej paczce jako nakładka `axon_shadery_1_21_11` (tylko format 75), więc osobna paczka nie jest już potrzebna; zostaje dla starych linków. Buduje ją `python3 zrodla/buduj_1_21_11.py` z aktualnej `QualityArmory-21-axon.zip`. Przy zmianie shaderów w `zrodla/shadery/` trzeba tę samą zmianę zrobić w `zrodla/shadery_1_21_11/` i przebudować zipy (`build_pack.py` albo szybciej `zrodla/dodaj_shadery.py`, potem `buduj_1_21_11.py`). Domyślna paczka i `QualityArmory-21-axon-1.21.11.zip` zostają bez zmian.

## Amunicja

Dziesięć typów amunicji z paczki QualityArmory (przedmiot `phantom_membrane`, `custom_model_data` 1–10) ma nowe modele 3D. Jeden przedmiot to jedna sztuka (liczbę pokazuje licznik w slocie). Numery i nazwy w pluginie zostają bez zmian, więc nic nie trzeba przestawiać w konfiguracji. Generuje je `zrodla/gen_ammo.py` (podgląd: `preview_ammo.py`), `build_pack.py` podmienia modele `qualityarmory:ammo/*`, a `dodaj_ammo.py` dopisuje je do gotowego zipa. Tekstury 128×128 leżą w `textures/axon/ammo_<nazwa>.png`.

| custom_model_data | Model | Opis |
|---|---|---|
| 1 | `ammo9mm` | nabój 9 mm |
| 2 | `ammo556` | nabój 5.56 |
| 3 | `ammo762` | nabój 7.62 |
| 4 | `ammoshotgun` | nabój śrutowy |
| 5 | `ammorpg` | rakieta RPG |
| 6 | `ammomusketball` | kula ołowiana z papierem |
| 7 | `ammo50cal` | nabój .50 cal |
| 8 | `ammo40m` | granat 40 mm |
| 9 | `ammomininuke` | mini-nuke z pasem ostrzegawczym |
| 10 | `ammofusion` | ogniwo fuzyjne (świecący rdzeń) |

## Skiny premium

Skin używa tego samego modelu co bazowa broń (te same elementy i pozycje, także celowanie), różni się tylko teksturą. Generuje je `gen.py` (słownik `SKINS`; AK ma własne malowania, reszta broni wspólne motywy z `generic_skin`), a `build_pack.py` dopisuje je do `assets/minecraft/items/crossbow.json`. Numery idą blokami po dziesięć na broń, bo oryginalne numery QA kończą się na 85.

Motywy: Złoto (złoto z grawerem, heban), Neon (czarny mat i karbon, świecące krawędzie cyan/magenta), Polar (biały, pomarańczowe i czarne pasy), Damast (stal damasceńska, czerwone drewno, mosiądz), Lawa (obsydian z żarzącymi się pęknięciami), Galaktyka (mgławica z gwiazdami, chromowane części), Holo (tęczowa folia holograficzna). Każda broń ma wszystkie siedem.

| Broń | custom_model_data | Kolejność motywów | name w QualityArmory (`/qa give <gracz> <name>`) |
|---|---|---|---|
| AK47 | 101–107 | Złoto, Neon, Polar, Damast, Lawa, Galaktyka, Holo | `ak47_<motyw>` |
| M4A1-S | 111–117 | Złoto, Neon, Lawa, Galaktyka, Polar, Damast, Holo | `m4a1s_<motyw>` |
| Remington | 121–127 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `remmington_<motyw>` |
| Makarov | 131–137 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `makarov_<motyw>` |
| AWP | 141–147 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `awp_<motyw>` |
| M16 | 151–157 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `m16_<motyw>` |
| MAC-10 | 161–167 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `mac10_<motyw>` |
| SKS | 171–177 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `sks_<motyw>` |
| Desert Eagle | 181–187 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `deagle_<motyw>` |
| SW1911 | 191–197 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `sw1911_<motyw>` |
| P30 | 201–207 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `p30_<motyw>` |
| MP5 | 211–217 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `mp5_<motyw>` |
| Uzi | 221–227 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `uzi_<motyw>` |
| SG553 | 231–237 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `sg553_<motyw>` |
| FAMAS | 241–247 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `famas_<motyw>` |
| Dragunov | 251–257 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `dragunov_<motyw>` |
| Kar98k | 261–267 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `kar98k_<motyw>` |
| SPAS-12 | 271–277 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `spas_<motyw>` |
| AS Val | 281–287 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `asval_<motyw>` |
| PPSh-41 | 291–297 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `ppsh41_<motyw>` |
| Glock 17 | 301–307 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `glock_<motyw>` |
| RPG-7 | 311–317 | Złoto, Neon, Lawa, Galaktyka, Damast, Polar, Holo | `rpg_<motyw>` |

`<motyw>` to `zloto`, `neon`, `lawa`, `galaktyka`, `polar`, `damast` albo `holo` (np. `deagle_holo`, numer 187).

Model w paczce to `qualityarmory:gun/<name>`. Na serwerze skin to „attachment” QualityArmory z `baseGun` ustawionym na bazową broń, więc przejmuje jej statystyki. Pliki z `serwer/attachments/` trzeba skopiować do `plugins/QualityArmory/attachments/` i zrestartować serwer. Skiny nie są do craftingu ani w sklepie QA. `baseGun` musi być dokładną nazwą broni w QualityArmory (`remington`, `mp5k`, `spas12`, a nie nazwy modeli `remmington`, `mp5`, `spas`), inaczej QA pisze przy starcie „Failed to load … because the base … does not exist” i skin nie działa. Skiny SW1911 i SG 553 działają tylko, gdy te bronie są w configu QA. Ich definicje leżą w `serwer/newGuns/` (`axon_sw1911.yml`: pistolet na 9mm, `id: 11`; `axon_sg553.yml`: karabinek na 556, `id: 27`; `id` to numer `custom_model_data` modelu z tabeli wyżej). Trzeba je skopiować do `plugins/QualityArmory/newGuns/` i zrestartować serwer.

## Mapa AxonMap (shader)

Paczka zawiera też shadery `rendertype_text` i `position_tex_color` (w nakładkach `axon_shadery*`, na 1.21–1.21.5) z pluginu [AxonMap](https://github.com/toMiXgaming/AXONMAP). Rysuje on mapę świata na cały ekran po wpisaniu `/mapa`. Shader rozpoznaje tylko mapy pluginu (po znaczniku w pierwszym wierszu), więc zwykłe napisy, tabliczki i mapy działają jak wcześniej. Przy otwartej mapie chowają też hotbar, serduszka i celownik. Źródła są w `zrodla/shadery/`, a `build_pack.py` dodaje je do zipa.

**Pełna mapa po stronie klienta** (część „Pełna mapa AxonMap po stronie klienta” w `rendertype_text`, AxonMap 0.4.0+): u gracza z paczką minimapy teren i znaczniki pełnej mapy to znaki czcionki `axonmap:minimapa` w dwóch niewidzialnych wyświetlaczach tekstu stojących w kamerze. Plugin przy WASD, scrollu i kliknięciu zmienia tylko ich przesunięcie, a klient interpoluje je w każdej klatce, więc mapa przesuwa się i przybliża płynnie. Mapy na ramkach niosą wtedy tylko przyciski, panele i napisy (przezroczysty piksel (32, 0) każdej mapy to flaga tego trybu). Bez paczki minimapy wszystko działa jak dawniej (cały obraz z serwera).

Ten sam shader rysuje pełnoekranowe GUI AxonCore (warsztaty, mini gry, skrzynie) z AxonOverlay. Zwykły ekran to 5×3 mapy (640×384 px). Ostry ekran to 10×6 map (1280×768 px): znacznik ma wtedy w ostatnim wierszu odwrócony wzór, numer kafla jest zapisany jako reszta z dzielenia przez 16 (piksele 8–23) i wynik dzielenia przez 16 (piksele 24–31). Ostry ekran jest skalowany gładko (piksel obrazu ma stały kolor, a krawędź między pikselami ma szerokość jednego piksela ekranu), a sprity i kursor są liczone w pikselach logicznych 640×384.


### Minimapa AxonMap

`rendertype_text` (oba zestawy: `zrodla/shadery/` i `zrodla/shadery_1_21_11/`, część „Minimapa AxonMap”) rysuje też minimapę z pluginu AxonMap. Teren nie jest w tej paczce: plugin po każdym wipe buduje osobną małą paczkę z kaflami mapy (czcionka `axonmap:minimapa`) i wysyła ją graczom nad tą paczką. Tutaj jest tylko shader.

Plugin stawia przy graczu niewidzialny wyświetlacz tekstu ze znakami tej czcionki. Shader rozpoznaje je po kolorze (R od 0xE0) i alfie tekstury (250 kafel terenu, 249 ramka i znaczniki), a z położenia wierzchołka względem kamery liczy pozycję i obrót kamery w każdej klatce, więc mapa w rogu ekranu przesuwa się i obraca płynnie. Kolor znaku niesie ustawienia gracza (róg, rozmiar, zasięg, kwadrat/koło, obrót) i położenie kafla albo znacznika. Bez paczki z pluginu shader nic nie rysuje, a zwykły tekst w świecie wygląda jak wcześniej.

### Kompas AxonMap

Ten sam `rendertype_text` (część „Kompas AxonMap”, oba zestawy shaderów) rysuje płynny kompas u góry ekranu: ciemny pasek z kreskami co 5°, literami stron świata (N na czerwono), złotym grotem na środku i okienkiem z kierunkiem w stopniach (0° = północ, 90° = wschód), a na pasku znaczniki celów (działka, osoby z działki, najbliższa struktura, punkty, miejsce śmierci) z odległością pod spodem. Cel poza paskiem to grot na jego końcu.

Znaki kompasu stoją w tym samym niewidzialnym wyświetlaczu tekstu co znaczniki minimapy (czcionka `axonmap:minimapa` z paczki pluginu, znaki 1 × 1 z alfą 249). Shader rozpoznaje je po kolorze z R od 0xF0 przy alfie 249: teksel niesie ustawienia (rozmiar, zakres 180°/120°) i wykładnik, a wykładnik 15 oznacza sam pasek. Cel ma w kolorze rodzaj, bit „bez napisu” i przesunięcie od kotwicy (G, B) razy 2^wykładnik bloków, więc mieści też cele oddalone o tysiące bloków. Kierunek kamery i położenie celu względem kamery shader liczy w każdej klatce, więc kompas obraca się płynnie niezależnie od TPS i pingu. Pasek ma szerokość 34/44/56% wysokości ekranu (nie zależy od skali GUI) i stoi na środku u góry, gdzie normalnie są bossbary.

Sprawdzone w prawdziwym kliencie 1.21.4 i 1.21.11 (obrót myszą, znaczniki, odległości, cele poza paskiem).
## Reaktor działki (AxonPlot)

Rdzeń działki z [AxonPlot](https://github.com/toMiXgaming/AXONPLOT) wygląda jak reaktor. Plugin stawia na bloku rdzenia ItemDisplay z przedmiotem `crying_obsidian` i `custom_model_data`, a `assets/minecraft/items/crying_obsidian.json` wybiera po tej liczbie model z `assets/axon/`. Zwykły crying obsidian (bez liczby) wygląda jak w vanilli.

Numer modelu to `7100 + 20 × skin + stan`, gdzie stan to 1 zasilony, 2 mało paliwa (przygaszony żółty, migocze), 3 wygaszony, 4 atak (czerwony, szybki puls). Kryształ nad reaktorem ma numer o 10 większy (wygaszony reaktor go nie ma).

| Skin | Obudowa | Kryształ | Zasilony świeci |
|---|---|---|---|
| 0 Standard | 7101–7104 | 7111–7114 | zielono |
| 1 Kwantowy | 7121–7124 | 7131–7134 | błękitnie |
| 2 Pustka | 7141–7144 | 7151–7154 | fioletowo |
| 3 Piekielny | 7161–7164 | 7171–7174 | turkusowo (ogień dusz) |
| 4 Królewski | 7181–7184 | 7191–7194 | różowo |
| 5 Miedziany | 7201–7204 | 7211–7214 | limonkowo (iskry w cewkach) |
| 6 Lodowy | 7221–7224 | 7231–7234 | mroźną bielą |
| 7 Słoneczny (Elita) | 7241–7244 | 7251–7254 | złotem (plazma słońca), aureola 7246–7249 |
| 8 Pryzmatyczny (Elita) | 7261–7264 | 7271–7274 | tęczą, aureola 7266–7269 |
| 9 Plazmowy (Elita) | 7281–7284 | 7291–7294 | fioletem (włókna plazmy), aureola 7286–7289 |

Skiny 7–9 są dla rangi Elita. Mają drugą materię obudowy (`deco.png`: złoto z emalią, szkło pryzmatu, chrom toroidów), więcej elementów (korona ośmiu promieni i medaliony słońca; kryształowe słupy, odłamki i piramida; cewki Tesli, pręty energii i cztery toroidy) i trzeci byt nad reaktorem: aureolę o numerze stanu + 5, którą AxonPlot kręci w drugą stronę niż kryształ. Aureola ma animowaną teksturę z biegnącym światłem. W Pryzmatycznym zasilony rdzeń, ozdoby, kryształ i aureola przelewają się tęczą.

![Skiny reaktora Elity](podglady/reaktor-elita.png)

![Skiny reaktora](podglady/reaktor-skiny.png)

Obudowa ma wgłębienia, więc plugin pokazuje ją w skali 1,2 (inaczej prawdziwy blok przebijałby przez okna). Energia w oknach, emiter na górze i kryształ są animowanymi teksturami (`.png.mcmeta`). Generator: `zrodla/gen_reactor.py`, podglądy i miniatury do menu w pluginie (`out/miniatury/`, kopiowane do `AXONPLOT/src/main/resources/reactor/`): `zrodla/preview_reactor.py`, dopisanie do gotowego zipa bez pełnej przebudowy: `zrodla/dodaj_reaktor.py` (pełna przebudowa `build_pack.py` też dodaje reaktor). Gotowe pliki są w `modele/reactor/`, podglądy w `podglady/reaktor-*`.

## Zrzut (AXON-Structure)

Model skrzyni zrzutu: oliwkowa skrzynia z okuciami, pasem ostrzegawczym, złożonym spadochronem na wieku i świecącą czerwoną lampą. Przedmiot `axon:zrzut` (komponent `item_model`, dowolny materiał), model `axon:block/zrzut`, tekstura `axon:item/zrzut` (64×64). Plugin AXON-Structure stawia w strukturze beczkę jako prawdziwy pojemnik i nad nią wyświetlacz przedmiotu z tym modelem; model jest odrobinę większy od bloku, więc beczki nie widać. Generator: `zrodla/gen_zrzut.py`, podgląd: `podglady/zrzut.png`.

## Śpiwór (AxonPlot)

Śpiwór na serwerze to zwykły blok `red_bed`, bo AxonPlot ustawia na nim punkt odrodzenia. Gra rysuje łóżko na stałe (materac na nóżkach) i paczka nie umie tego kształtu schować, więc `zrodla/gen_spiwor.py` robi z niego polówkę ze śpiworem:
- `minecraft:entity/bed/red` – kształt łóżka przemalowany na polówkę (stalowa rama z rdzą, oliwkowe płótno),
- `blockstates/red_bed.json` z modelami `axon:block/spiwor_glowa` i `axon:block/spiwor_nogi` – na płótnie leży oliwkowy, pikowany śpiwór z suwakiem, wywiniętym kołnierzem i zrolowaną poduszką (gra rysuje model bloku łóżka od 1.21.4; na 1.21–1.21.3 widać samą polówkę),
- `items/red_bed.json` → `axon:block/spiwor_rolka` – w ekwipunku i w ręku śpiwór zwinięty w rulon z paskami (1.21.4+).

Zmienia się każde czerwone łóżko. Tekstury są w `axon:block/`, bo model zwykłego bloku bierze tylko atlas bloków. `build_pack.py` i `buduj_1_21_11.py` wołają `patch()`, a gotowe zipy łata `python3 zrodla/gen_spiwor.py <zip>...`. Podgląd: `podglady/spiwor.png`.

## Rekwizyty do struktur (AXON-Structure)

`zrodla/gen_rekwizyty.py` robi dwa modele stawiane przez plugin AXON-Structure jako wyświetlacze przedmiotów:

- `axon:wrak_mi8` – wrak śmigłowca Mi-8 na lądowisku jednostki wojskowej: przeszklony kokpit, otwarte drzwi przesuwne (da się wejść do środka po skrzynię), silniki, połamane łopaty, belka ogonowa z szachownicą, zbiorniki paliwa. Model opisany jest w kratkach `jednostka.axs`; plugin rysuje go ze skalą 8, a kolizję dają bariery w pliku struktury. Podgląd: `podglady/wrak_mi8.png`.
- `axon:lokomotywa` – opuszczona spalinowa lokomotywa manewrowa do zajezdni kolejowej (pomarańczowo-kremowa, rdza i graffiti): krótka i długa maska, kabina z otwartymi drzwiami (da się wejść po stopniu do skrzyni w środku), pulpit, dwa wózki, zderzaki w pasy. 14 × 3 kratki, plugin rysuje ją ze skalą 16/3 (3 jednostki modelu na kratkę), środek modelu to środek toru 2,5 kratki nad spodem kratki z szynami i 7 kratek od czoła. Kolizję dają bariery w strukturze (opis w nagłówku `zrodla/gen_lokomotywa.py`). Dopisanie do gotowego zipa: `zrodla/dodaj_lokomotywe.py`. Podgląd: `podglady/lokomotywa.png`.
- `axon:lozko` – metalowe łóżko z materacem w paski, wojskowym kocem i poduszką. Plugin stawia je zamiast łóżek z Minecrafta (poza oazą). Podgląd: `podglady/lozko.png`.

Meble z `zrodla/gen_meble.py` (jedna kratka, przód na południe): `axon:regal` (regał z segregatorami), `axon:kartoteka` (szafa kartotekowa), `axon:umywalka`, `axon:warsztat` (stół z imadłem), `axon:kuchenka` (kuchenka gazowa), `axon:piecyk` (koza), `axon:radiostacja`, `axon:biurko` (z komputerem), `axon:kroplowka`, `axon:kosz`, `axon:szlifierka` oraz drzwi `axon:drzwi_drewniane` i `axon:drzwi_stalowe` (dwie kratki wysokości, płyta na środku, plugin przestawia je przy otwieraniu). Plugin stawia je zamiast bloków wymienionych w `meble.bloki` i `meble.drzwi` w configu. Podglądy: `podglady/meble.png`, `podglady/meble-2.png`.

Meble do nowych struktur (stacja Oilen, kiosk, fastfood, osiedle, zajezdnia, elektrownia, galeria) z `zrodla/gen_sklep.py`, też przód na południe:

| Model | Co to | Blok w strukturze (`meble.bloki`) |
|---|---|---|
| `axon:kasa` | kasa fiskalna z szufladą i wyświetlaczem (stoi na ladzie) | `ender_chest` |
| `axon:lada` | lada sklepowa z witryną, półki od strony sprzedawcy | `jack_o_lantern` |
| `axon:kibel` | kompakt WC ze spłuczką, podniesiona deska | `end_portal_frame` |
| `axon:regal_sklepowy` | regał z puszkami, słoikami, kartonami i butelkami | `bee_nest` |
| `axon:lodowka` | przeszklona lodówka na napoje (2 kratki) | `calibrated_sculk_sensor` |
| `axon:dystrybutor` | dystrybutor paliwa z licznikiem i pistoletem (2 kratki) | `damaged_anvil` |
| `axon:rozdzielnia` | szafa elektryczna z licznikami | `sticky_piston` |
| `axon:frytkownica` | frytkownica gastronomiczna z koszykami | `vault` |
| `axon:kanistry` | sterta kanistrów | `respawn_anchor` |
| `axon:wozek` | porzucony wózek sklepowy | `lodestone` |

Dopisanie do gotowego zipa bez pełnej przebudowy: `zrodla/dodaj_sklep.py`, podgląd: `zrodla/preview_sklep.py`. Gotowe pliki w `modele/`, podglądy `podglady/sklep.png` (przód) i `podglady/sklep-tyl.png`.

![Meble do nowych struktur](podglady/sklep.png)

Trzecia i czwarta partia mebli (szpital, koszary, warsztat, dom; nośniki to szulkery) z `zrodla/gen_meble_struktury.py` (przód na południe, w AXON-Structure stoją na szkliwionej terakocie zamiast bloków udających przedmioty):

| Model | Co to | Blok w strukturze (`meble.bloki`) |
|---|---|---|
| `axon:krzeslo` | drewniane krzesło z tapicerką | `orange_glazed_terracotta` |
| `axon:krzeslo_zniszczone` | to samo krzesło z wyłamanym oparciem (wariant zapasowy, np. dla co 4. krzesła; model w `zrodla/dekoracje_v4.zip`) | nieprzypisany |
| `axon:stol` | stół | `yellow_glazed_terracotta` |
| `axon:szafa` | dwudrzwiowa szafa (2 kratki) | `cyan_glazed_terracotta` |
| `axon:lawka` | ławka parkowa | `blue_glazed_terracotta` |
| `axon:kartony` | sterta kartonów | `brown_glazed_terracotta` |
| `axon:worki` | worki jutowe | `white_glazed_terracotta` |
| `axon:skrzynka_warzywa` | skrzynka z warzywami | `lime_glazed_terracotta` |
| `axon:zabawki` | regał z zabawkami | `pink_glazed_terracotta` |
| `axon:automat_gier` | automat do gier (2 kratki) | `purple_glazed_terracotta` |
| `axon:sterta_opon` | sterta opon | `black_glazed_terracotta` |
| `axon:kaloryfer` | żeliwny kaloryfer | `gray_glazed_terracotta` |
| `axon:pralka` | pralka | `light_gray_glazed_terracotta` |
| `axon:kanapa` | segment kanapy | `red_glazed_terracotta` |
| `axon:garnek` | garnek na stojaku | `light_blue_glazed_terracotta` |
| `axon:maszyna` | silnik z pompą | `magenta_glazed_terracotta` |
| `axon:gruz` | kupka gruzu | `green_glazed_terracotta` |
| `axon:stol_operacyjny` | stalowy stół operacyjny | `white_shulker_box` |
| `axon:lozko_szpitalne` | szpitalne łóżko na kółkach | `light_gray_shulker_box` |
| `axon:wozek_inwalidzki` | wózek inwalidzki | `gray_shulker_box` |
| `axon:spind` | metalowy spind (2 kratki) | `black_shulker_box` |
| `axon:paleta_towaru` | paleta z foliowanym towarem | `brown_shulker_box` |
| `axon:regal_magazynowy` | regał magazynowy (2 kratki) | `orange_shulker_box` |
| `axon:butla_gazowa` | dwie butle gazowe | `red_shulker_box` |
| `axon:tokarka` | tokarka | `yellow_shulker_box` |
| `axon:stol_odpraw` | stół odpraw z mapą | `lime_shulker_box` |
| `axon:krzeslo_biurowe` | krzesło biurowe | `green_shulker_box` |
| `axon:lodowka_domowa` | domowa lodówka (2 kratki) | `cyan_shulker_box` |
| `axon:lampa_podlogowa` | lampa podłogowa (2 kratki) | `light_blue_shulker_box` |
| `axon:lozko_pietrowe` | prycza piętrowa (2 kratki) | `blue_shulker_box` |
| `axon:skrzynia_amunicji` | skrzynie amunicyjne | `purple_shulker_box` |
| `axon:beben_kabla` | bęben z kablem | `magenta_shulker_box` |
| `axon:komoda` | komoda | `pink_shulker_box` |
| `axon:fotel` | fotel | `shulker_box` |

Dopisanie do gotowego zipa: `zrodla/dodaj_meble_struktury.py` (pełna przebudowa `build_pack.py` też je dodaje), podgląd `zrodla/preview_meble_struktury.py`. Opony nazywają się `sterta_opon`, bo `axon:opony` ma ten sam numer w `barrier.json` co `zlomiarz_naramienniki`.

![Meble do struktur, trzecia partia](podglady/meble-struktury.png)

### Auta i telewizor do blokowiska

`zrodla/gen_auta.py` robi porzucone auta stawiane z sekcji `modele:` pliku struktury oraz telewizor jako mebel:

- `axon:auto_sedan` – srebrny sedan: uchylona maska nad pustą komorą silnika, pajęczyna na przedniej szybie, flak, jedno koło ukradzione (stoi na pustaku), drzwi pasażera z innego, czerwonego auta.
- `axon:auto_sedan_spalony` – ten sam model, wypalony: rdza, sadza, bez szyb.
- `axon:auto_kombi` – zielone kombi z relingami, otwarte drzwi kierowcy, dwa flaki, oderwany zderzak.
- `axon:telewizor` – telewizor z kineskopem i anteną „królicze uszy”, rozbity ekran. Mebel jednej kratki (przód na południe), w strukturze blok `loom` (`meble.bloki` w configu AXON-Structure).

Auta mają 2 × 4 kratki, plugin rysuje je ze skalą 2, a środek modelu leży 0,75 kratki nad gruntem w środku obrysu: w `.axs` przy obrocie 0 (przód na północ) to `x0 + 1, y + 0.75, z0 + 2`, przy obrocie 90 `x0 + 2, y + 0.75, z0 + 1`. Kolizję dają bariery w obrysie w dwóch warstwach. Dopisanie do gotowego zipa: `zrodla/dodaj_auta.py`, podgląd: `zrodla/preview_auta.py`, gotowe pliki w `modele/`, podgląd `podglady/auta.png`.

![Auta i telewizor](podglady/auta.png)

## AxonCore: przedmioty, narzędzia, stanowiska, pojemniki i wraki (styl PRL)

`zrodla/gen_axoncore.py` (moduły w `zrodla/axoncore/`) robi wszystko, czego potrzebuje system craftingu AxonCore i plugin [Axon-items](https://github.com/toMiXgaming/Axon-items). Styl to PRL: wyblakła emalia, oliwka, rdza, sklejka i kremowe obudowy. Modele 3D (poza stanowiskami, które mają własne tekstury) są złożone z prostopadłościanów pokrytych kafelkami jednego atlasu materiałów 64×64 (`axon:block/axoncore_atlas`, kafelki 8×8 w `axoncore/atlas.py`). Przedmioty mają postać `axon:<nazwa>` (komponent `item_model`, model `axon:block/<nazwa>`), tak jak meble.

Dopisanie do gotowego zipa (razem z kopią `-1.21.11`): `zrodla/dodaj_axoncore.py`. Pełna przebudowa `build_pack.py` też je dodaje. Gotowe pliki są w `modele/axoncore/`, podglądy w `podglady/axoncore-*.png`.

| Co | Nazwy | Jak trafia do gry |
|---|---|---|
| Ikony 2D | `scrap`, `metal_fragments`, `steel`, `hqm`, `gunpowder`, `cloth`, `pipe`, `spring`, `stock`, `screw`, `rivet`, `silencer`, `scope`, `body_pistol`, `pump_mechanism`, `body_smg`, `body_semi`, `body_rifle`, `body_sniper`, `rusty_tools`, `gears`, `repair_kit`, `tech_notes`, `blueprint` | Axon-items ustawia `item_model` = `axon:<id>` z `items.yml` |
| Narzędzia 3D | `steel_axe`, `steel_pickaxe`, `steel_shovel`, `steel_hoe`, `hardened_axe`, `hardened_pickaxe` | jak wyżej |
| Narzędzia vanilla | drewniane, kamienne i diamentowe (żelazne zostają vanilla): siekiera, kilof, łopata, motyka (po ok. 45–55 elementów, własna tekstura 256×256, lekki klimat rdzy) | nadpisane `minecraft:item/<narzędzie>`, u wszystkich |
| Bloki vanilla | stół rzemieślniczy, piec (zwykły i zapalony), ognisko (zapalone i zgaszone), beczka (zamknięta i otwarta), skrzynia pojedyncza i podwójna | nadpisane modele bloków i tekstura `entity/chest`, u wszystkich |
| Stanowiska | `warsztat_t1`, `warsztat_t2`, `warsztat_t3` (każdy też z `_zuzycie1`, `_zuzycie2`, `_zuzycie3`), `piec_hutniczy`, `piec_hutniczy_on`, `recykler`, `recykler_kolo`, `stol_badan`, `stol_naprawczy` | wyświetlacz przedmiotu, jedna kratka, przód na południe |
| Pojemniki | `beczka`, `beczka_paliwa`, `beczka_rdza` (każda też jako `_rozbita`), `skrzynia_drewniana`, `skrzynka_narzedziowa`, `szafka_medyczna`, `skrzynka_jedzenie`, `skrzynia_wojskowa` (2 kratki), `skrzynia_elitarna`, `spadochron` | wyświetlacz przedmiotu, przód na południe |
| Wraki | `wrak_fiat_126p`, `wrak_polonez`, `wrak_zuk`, `wrak_nysa`, `wrak_star_266`, `wrak_autosan`, `wrak_ursus`, `wrak_wsk` | rekwizyt z sekcji `modele:` struktury, przód na północ |

Beczki (`zrodla/axoncore/barrels.py`) mają własny model i tekstury 128×128 (`axon:item/beczka`, `beczka_paliwa`, `beczka_rdza`), wspólne dla wersji rozbitych i dla podmienionej beczki z Minecrafta. Korpus to pięć stykających się brył bez nakładających się ścian, więc wieko nie migocze. Podgląd: `podglady/axoncore-beczki.png`.

Skrzynie i pozostałe pojemniki (`zrodla/axoncore/crates.py`: `skrzynia_drewniana`, `skrzynka_narzedziowa`, `szafka_medyczna`, `skrzynka_jedzenie`, `skrzynia_wojskowa`, `skrzynia_elitarna`) też mają własny model i teksturę 128×128 (`axon:item/<nazwa>`). Każda to korpus, wieko położone na korpusie i kilka detali przyklejonych z zewnątrz, bez brył nachodzących na siebie, więc nic nie migocze; deski, opaski i napisy są namalowane na teksturze. Tekstura zwykłej skrzyni z Minecrafta (`entity/chest`) ma 128×128 i ten sam styl: deski z usłojeniem, stalowe kątowniki z nitami, mosiężny zamek. Podgląd: `podglady/axoncore-skrzynie.png`.

Stanowiska (warsztaty T1–T3 z trzema etapami zużycia, piec hutniczy, recykler z kołem, stół badań, spadochron) mają własną teksturę modelu liczoną w `zrodla/axoncore/surface.py`, a nie rozciągnięte kafelki 8×8. Każda widoczna ściana dostaje własny prostokąt w teksturze, zawsze 4 piksele na jednostkę (64 na blok), więc deski, blacha i cegły mają wszędzie tę samą skalę. Drewno to deski o różnych odcieniach ze szwami, słojami, sękami i gwoździami, stal jest szczotkowana, emalia ma odpryski przy krawędziach, a rdza rośnie z etapem zużycia. Ściany zasłonięte przez sąsiednią bryłę nie są rysowane, a ściany w jednej płaszczyźnie (powód migania) są rozsuwane o 0,03. Zacienienie przy stykach brył jest wypalone w teksturze. Podgląd: `podglady/axoncore-warsztaty.png`.

Beczki przy drogach działają jak w Rust: gracz je niszczy, wtedy plugin podmienia model na `<beczka>_rozbita` (wgnieciony dół, wieko na ziemi, łup w środku), prawy klik otwiera łup, a po czasie beczka odnawia się w tym samym miejscu.

### Znacznik X przy ścinaniu drzew

AxonMapGenerator pokazuje na pniu rąbanego drzewa znacznik X: trafienie w niego zadaje podwójne obrażenia, a X przeskakuje w inne miejsce. Wcześniej był rysowany z cząsteczek; teraz to model z paczki, jak X namalowany sprayem do znakowania drzew do wycinki: pomarańczowo-czerwona farba z ciemniejszym obrysem (widoczny też na jasnej brzozie), mgiełka na brzegach, zacieki i kropki farby.

| Przedmiot | Kiedy |
|---|---|
| `axon:znacznik_x` | zwykły X; tekstura 32×32 lekko pulsuje (8 klatek, `.png.mcmeta`) |
| `axon:znacznik_x_trafiony` | błysk na chwilę po trafieniu: X rozgrzany do żółto-białego |

Model to płytka 16×16 o grubości 0,5 px z teksturą z przodu i z tyłu (bez boków), środek płytki w środku modelu, więc plugin stawia ItemDisplay z transformacją `NONE` dokładnie w punkcie X i obraca go do ściany pnia. Generator: `zrodla/axoncore/znacznik_x.py` (wołany z `gen_axoncore.py`, więc pełna przebudowa go zawiera), łatka gotowych zipów: `zrodla/dodaj_znacznik_x.py`, podgląd na korze świerka, brzozy, dębu i palmy: `podglady/znacznik-x.png` (`cd zrodla && python3 -m axoncore.znacznik_x`).

### HP beczek

Beczka ma pulę HP zamiast stałej liczby uderzeń. Paczka daje trzy stany wyglądu każdej beczki (`beczka`, `beczka_paliwa`, `beczka_rdza`), a liczenie HP należy do pluginu (AXON-Structure; w tym repo nie ma jego kodu):

| HP | model |
|---|---|
| powyżej 66% | `<beczka>` |
| 66% i mniej | `<beczka>_uszkodzona_1` (plamy rdzy, wgniecenia z dziurami) |
| 33% i mniej | `<beczka>_uszkodzona_2` (więcej dziur, rozerwany szew, kałuże oleju) |
| 0 | `<beczka>_rozbita` (łup jak dotąd) |

Zasady po stronie pluginu: obrażenia sumują się do zniszczenia, odnowienie przywraca pełne HP i model `<beczka>`, a model zmienia się tylko przy przekroczeniu progu. Propozycja obrażeń (HP beczki 100): pięść 5, kij i narzędzia drewniane 15, łom, siekiera i bronie białe 25, pistolet 20, karabin szturmowy i SMG 34, strzelba 50, snajperka i RPG 100. Wartości, nazwa pliku konfiguracji i pasek HP (np. krótki napis nad beczką po trafieniu) ustawia się w pluginie. Generator: `zrodla/gen_pojemniki.py` (funkcja `uszkodzenia`), podgląd: `podglady/beczki-hp.png`.

Skrzynia zrzutu to dalej `axon:zrzut` z `gen_zrzut.py`. `spadochron` to rozłożona czasza do zawieszenia nad nią w czasie spadania.

Etapy zużycia warsztatów: 0 nowy, 1 porysowany, 2 zardzewiały, 3 rozbity (bez narzędzi i drobnych części). `recykler_kolo` to osobne koło zamachowe na zachodnim boku recyklera (oś X, środek w (-0,5, 8, 8)), plugin obraca je, kiedy recykler pracuje. `skrzynia_wojskowa` sięga od środka wyświetlacza 1,5 kratki na zachód i 0,5 na wschód.

Pojemniki z beczkami, apteczką, skrzynką narzędziową i kartonem są węższe niż kratka, więc nie zakryją pełnego bloku-nośnika (np. beczki), tak jak zakrywa go `zrzut`. Przy przebudowie łupu w AXON-Structure trzeba dla nich wybrać mniejszy nośnik albo powiększyć wyświetlacz.

Wraki leżą w modelu w zmniejszonej skali, a plugin rysuje je z transformacją `NONE` i skalą z tabeli. Wtedy mają prawdziwe wymiary (1 kratka = 1 m). Środek modelu (8 8 8) leży w środku obrysu, tyle kratek nad gruntem, ile podaje tabela. Kolizję dają bariery w strukturze, tak jak przy autach.

Każdy wrak ma własną teksturę `axon:item/<wrak>` (ok. 48 pikseli na metr, `surface.SolidModel`): lakier z odpryskami i zaciekami rdzy, przerdzewiałe płaty blachy, szyby z odbiciem i pęknięciami, chrom, lampy i opony. Wcześniej każda ściana brała jeden kafelek 8×8 z atlasu rozciągnięty na całą długość auta.

| Wrak | Skala | Środek nad gruntem | Obrys (kratki) |
|---|---|---|---|
| `wrak_fiat_126p` | 1.078 | 0,54 | 1,4 × 3,1 |
| `wrak_polonez` | 1.496 | 0,75 | 1,7 × 4,3 |
| `wrak_zuk` | 1.565 | 0,78 | 1,9 × 4,5 |
| `wrak_nysa` | 1.6 | 0,80 | 1,9 × 4,6 |
| `wrak_star_266` | 2.435 | 1,22 | 2,5 × 7 |
| `wrak_autosan` | 3.478 | 1,74 | 2,5 × 10 |
| `wrak_ursus` | 1.252 | 0,63 | 1,8 × 3,6 |
| `wrak_wsk` | 1.0 | 0,50 | leży na boku, ok. 1 × 2 |
| `wrak_czolg` | 3.13 | 1,56 | 3,3 × 9 (z lufą; kadłub 6,2 m, wys. 2,6 m) |
| `wrak_karetka` | 1.6 | 0,80 | 1,9 × 4,6 (Nysa sanitarka) |
| `wrak_wagon_towarowy` | 3.478 | 1,74 | 2,9 × 10 (kryty, dwuosiowy) |
| `wrak_wagon_osobowy` | 4.87 | 2,44 | 2,9 × 14 (skrócony, na dwóch wózkach) |

![Warsztaty i stanowiska](podglady/axoncore-warsztaty.png)
![Stanowiska i pojemniki](podglady/axoncore-stanowiska-pojemniki.png)
![Wraki](podglady/axoncore-wraki.png)
![Wrak czołgu](podglady/wrak-czolg.png)
![Wrak karetki](podglady/wrak-karetka.png)
![Wagony](podglady/wagony.png)
![Bloki vanilla](podglady/axoncore-bloki.png)
![Narzędzia](podglady/axoncore-narzedzia.png)
![Narzędzia stalowe](podglady/narzedzia-stalowe.png)

## Surowa Siarka (ruda w głazach i przedmiot)

Na serwerze nie ma miedzi: ruda miedzi w głazach AxonOre (i w kopalniach AXON-Structure) daje tylko **Surową Siarkę**. Paczka pokazuje to w grze:

| Co | Plik w paczce | Wygląd |
|---|---|---|
| Ruda w głazie | `minecraft:block/copper_ore`, `deepslate_copper_ore` (tekstury 16×16) | kamień (albo łupek) z cytrynowymi kryształami siarki i żółtym nalotem; złoto w vanilli jest pomarańczowe, więc się nie mylą |
| Surowa Siarka | `assets/minecraft/items/yellow_dye.json`: `custom_model_data` 10001 → `axon:block/surowa_siarka` | żółta grudka z kryształowymi ściankami; zwykły żółty barwnik (bez liczby) wygląda jak w vanilli |
| `axon:surowa_siarka` | `assets/axon/items/surowa_siarka.json` | ta sama grudka, gdyby plugin ustawiał `item_model` |

Na 1.21–1.21.3 to samo jest w nakładce `axon_1_21_0` jako `overrides` (`legacy_1_21_0/yellow_dye.json`). Siarkę jako żółty barwnik z liczbą 10001 tworzą AxonOre i AxonPlot, a Axon-items przyjmuje ją jako składnik `minecraft:yellow_dye#10001`. Źródło: `zrodla/axoncore/siarka.py` (dodaje je też `gen_axoncore.py` przy pełnej przebudowie), dopisanie do gotowych zipów: `zrodla/dodaj_siarke.py`. Gotowe pliki: `modele/siarka/`, podgląd: `podglady/surowa-siarka.png`.

![Surowa Siarka](podglady/surowa-siarka.png)

## Tablica wyników (AxonScoreboard)

Panel tablicy po prawej stronie ekranu: ciemne tło z zaokrąglonymi rogami zamiast szarego prostokąta, nagłówek z logo AXONCORE, kolorowy pasek z lewej, cienkie linie oddzielające, jednokolorowe ikony 8×8 (profil, portfel, działka, rajd, wipe, PvP, Oaza…) i gładkie paski postępu (zdrowie, paliwo reaktora, wipe). Podgląd: `podglady/tablica-wynikow.png` (render czcionką vanilli 1.21.4 i geometrią tablicy z klienta, na danych z serwera testowego).

Wszystko to znaki w czcionce `minecraft:default` (klient łączy `font/default.json` ze wszystkich paczek, więc vanilla zostaje bez zmian):

| Znaki | Co to |
|---|---|
| U+EA00, U+EA01 | tło nagłówka i jego akcent (biały, barwiony kolorem tekstu) |
| U+EA02 | logo AXONCORE (rysowane 3× gęściej, ostre przy każdej skali GUI) |
| U+EA03, U+EA04 | kafel wiersza i stopki (255 px, wychodzi za prawą krawędź ekranu) |
| U+EA05, U+EA06 | linia oddzielająca i pasek z lewej (barwione akcentem) |
| U+EA10–U+EA1F | ikony, rysowane 4× gęściej |
| U+EA40–U+EA54 | pasek postępu w 21 krokach (0–100%) |
| U+EB00–U+EB08, U+EB10–U+EB18 | odstępy −1…−256 i +1…+256 px |

Białe elementy przyjmują kolor tekstu, więc logo, akcent i linie mają kolor skina GUI gracza (Elita złoty). Szerokości znaków muszą się zgadzać z AxonScoreboard (`pack/PackGlyphs.java`); `axoncore/tablica.py` liczy je jak klient i przerywa budowanie, gdy coś się zmieni. AxonScoreboard pokazuje panel tylko graczom, którzy wczytali paczkę; reszta widzi zwykłą tablicę. Shaderów to nie rusza.

Generator: `zrodla/axoncore/tablica.py` (woła go `gen_axoncore.pliki()`), łatka gotowych zipów: `python3 zrodla/dodaj_tablice.py`.

Mała czcionka `axon:maly` (`assets/axon/font/maly.json`, AxonScoreboard → Wygląd → Czcionka): tekstury vanilli
(ascii, accented, nonlatin_european) z wysokością 3/4, reszta znaków przez `reference` do `minecraft:default`.
Listy znaków: `zrodla/axoncore/maly_znaki.json` (kopia z 1.21.4). Tło do barwienia ma 5 poziomów krycia
(242, 188, 128, 72, 32): U+EA60–U+EA68 i U+EA70–U+EA75.

Od AxonScoreboard 1.3 panel ma też tło do barwienia skinem (U+EA60–U+EA68: nagłówek, wiersz i stopka
w trzech poziomach przezroczystości), ozdobę nagłówka (U+EA69) i wzór wierszy (U+EA6A) dla skinów VIP i Elity.

### Panel HUD (AxonScoreboard 1.6)

Druga odmiana tablicy: zaokrąglony panel w wybranym rogu ekranu i w wybranej skali, zamiast sidebara po prawej.
Plugin wysyła panel jako tytuły **dwóch różowych bossbarów**: w pierwszym jest tło (znaczniki), w drugim tekst
(pasek różowego bossbara jest w paczce przezroczysty: `textures/gui/sprites/boss_bar/pink_*.png`). Shader
`rendertype_text` przenosi oba do rogu. Dwie warstwy są potrzebne, bo 1.21.6+ nie ma w GUI głębi i w obrębie jednego
napisu układa znaki według tekstury; osobny napis, który nachodzi na poprzedni, rysuje nad nim. Bossbar z tekstem leży
19 px niżej, co shader odejmuje.

- jedna czcionka `axon:hud`: znak to `U+F0000 + wiersz·0x1000 + numer znaku` (lista w `hud_znaki.txt` pluginu);
  wiersz 0 to tytuł i baner, wiersz k+1 to linia k (18 + 9k px niżej), 24 linie na panel i powiadomienia,
- kolor znaku to znacznik, R/16 to rodzaj: 64–79 tekst panelu, 80–95 tło, 96–111 linia oddzielająca, 112–127 pasek,
  128–143 powiadomienie, 144–159 tekst banera, 160–175 pas banera, 176–191 pasek czasu powiadomienia;
  młodsze 4 bity R to róg i skala. Kolor tekstu jest w G i B (RGB 4-4-4) z 4 bitami sumy kontrolnej, więc zwykłe napisy
  (tytuły okien itd.) nie są ruszane,
- tło to znak skinu U+E100 + numer (grafit, lód, szmaragd, ametyst, korona, zorza): kafel 2×2 z kolorami tła, nagłówka
  i akcentów (alfa 253 w tle to znak rozpoznawczy), 1024 × 1024 px, z którego shader rysuje panel z zaokrągleniem,
  cieniem, nagłówkiem, paskiem akcentu i lśnieniem skinów Elity,
- efekty: paski rysowane gładko z gradientem i przesuwającym się połyskiem, pulsująca czerwona obwódka w rajdzie
  i ataku, wysuwane powiadomienia z pionowym paskiem czasu, baner na środku ekranu z pasem, który gaśnie sam.
  Czas liczy shader z zegara gry (tick startu jest w znaczniku), więc animacje są płynne bez pakietów co klatkę,
- symbole spoza bitmap vanilli, których używa plugin (strzałki ⬆⬈➡…, ✖ ♛ ✈ ✦ ✪ ⛁ ✚ ▂ ▆), są w czcionce HUD jako bitmapy
  z GNU Unifont 16 (SIL OFL 1.1), żeby przesuwały się razem z linią.

Sprawdzone w prawdziwym kliencie 1.21.4 i 1.21.11 (panel, paski, alarm, powiadomienia, baner; napisy w ekwipunku bez
zmian). Generator: `zrodla/axoncore/hud.py` (woła go `tablica.pliki()`).
Uwagi: każdy inny różowy bossbar na serwerze też nie będzie miał paska (sam napis zostaje). Bossbar innego pluginu,
który pokaże się przed naszymi, przesuwa panel o 19 px w dół.

## Wgranie na serwer

Repo musi być **publiczne**, inaczej gracze nie pobiorą paczki. W `plugins/QualityArmory/config.yml`:

```yaml
DefaultResourcepackOverride: true
DefaultResourcepack:
  '0': https://github.com/ZombieStriker/QualityArmory-Resourcepack/releases/download/latest/QualityArmory.zip
  1-21-4: https://raw.githubusercontent.com/toMiXgaming/QualityArmory-texturepack/main/QualityArmory-21-axon.zip
```

Klucze to wersje Minecrafta, od których QA wysyła dany link. Jeśli serwer wpuszcza też klientów 1.21–1.21.3 (np. przez ViaVersion), można dodać ten sam link pod `1-21`, bo ta paczka działa i na nich (nie sprawdzone z samym pluginem).

`DefaultResourcepackOverride` musi być `true`, inaczej QualityArmory wyśle swoją paczkę. Paczka jest wysyłana przy wejściu na serwer, więc po zmianie trzeba wejść ponownie (`/qa reload` jej nie wysyła).

## Jak działa celowanie

QualityArmory przy celowaniu przekłada broń do drugiej ręki, więc pozycja przy celowaniu to `display.firstperson_lefthand`. Pozostałe pozycje (biodro, trzecia osoba, GUI, ziemia) są przejęte z modeli QualityArmory, bo nowe modele leżą w tym samym układzie (wylot lufy, wysokość osi, długość).

- AK47 i M4A1-S: oko tuż za tylnym celownikiem, broń przechylona o 2,5°, muszka na krzyżyku. M4 ma cienki, otwarty przeziernik.
- Makarov PM: tak samo, oko kilka jednostek za szczerbinką, przechył 2,5°, muszka w szczerbince na krzyżyku. Oryginalny model QA nie ma pozycji `head`, więc nowy też jej nie ma.
- Remington: bez prawdziwego celowania (właściciel serwera tak zostawił).
- M16A2 i MAC-10: oko za otwartym przeziernikiem (jak M4), przechył 2,5°. SKS: oko za szczerbinką, przechył 2,5°.
- AWP: celowanie przez lunetę. Luneta jest pustą rurą z krzyżem w środku, a przy celowaniu broń jest skrócona wzdłuż (skala 0,3) i poszerzona (2,2), żeby przez rurę było widać świat z krzyżem na środku ekranu (QA też skraca AWP przy celowaniu).
- AWP, MAC-10 i SKS leżą w modelach QA wzdłuż osi Z, nie X; `gen.py` obsługuje to przez `ax='z'` w ramce broni.
- Desert Eagle, SW1911 i P30: oko za szczerbinką, przechył 2,5°, muszka z białymi kropkami na krzyżyku.
- MP5 i SG 553: oko za bębenkowym przeziernikiem, muszka w pierścieniu. Uzi, FAMAS (szczerbinka w rączce) i Kar98k (szczerbinka V): oko za tylnym celownikiem, przechył 2,5°. Kar98k przy celowaniu jest rysowany ok. 2,8 raza większy wokół oka, bo w skali QA komora i szczerbinka były bliżej oka niż przednia płaszczyzna kamery i gra je ucinała (obraz wygląda tak samo, tylko nic nie jest ucięte). Uzi, FAMAS, Dragunov i Kar98k leżą w modelach QA wzdłuż osi Z.
- Dragunov: celowanie przez lunetę PSO z siatką „szewronów”, tak jak AWP (broń skrócona wzdłuż, rura z krzyżem na środku ekranu).
- SPAS-12: szczerbinka na komorze i muszka na osłonie lufy, oko za szczerbinką, przechył 2,5°, broń przy celowaniu 3,5 raza większa (z tego samego powodu co Kar98k). Kolba złożona wzdłuż lewego boku, żeby nie zasłaniała celownika.

## Zestawy pancerzy (modele 3D)

Dziewięć zestawów. Każdy ma hełm/czapkę, kamizelkę, naramienniki (nałokietniki i opaskę), ochraniacze (pas, nakolanniki, kabura udowa), buty i rękawice. Ręce, nogi i boki tułowia zostają w skórce gracza, więc gracze w tym samym zestawie dalej się różnią. Tylko `ghillie` ma pełny strój (kurtkę z rękawami i spodnie). Każdy element to osobny model 3D z własną teksturą 128×128, generowany przez `zrodla/gen_pancerze.py` (podgląd: `zrodla/preview_pancerze.py`, pliki w `modele/<zestaw>_<element>.json`). Przedmioty mają postać `axon:<zestaw>_<element>` (komponent `item_model`, model `axon:block/<zestaw>_<element>`, tekstura `axon:item/<zestaw>_<element>`).

| Zestaw | Klasa | Wygląd | Elementy w modelu |
|---|---|---|---|
| `cien` | lekki | czerń i grafit, rip-stop | czapka patrolowa z zestawem słuchawkowym i chustą, nosidło płyt z ładownicami, spodnie z kaburą na udzie |
| `lis` | lekki/średni | kamuflaż woodland | kapelusz polowy, lekka kamizelka z ładownicami, plecak z zrolowaną karimatą |
| `legion` | średni | MultiCam | hełm balistyczny z szynami i mocowaniem noktowizora, nosidło płyt z taśmami PALS, ładownice, radio |
| `bastion` | ciężki | coyote i matowe płyty | ciężki hełm balistyczny, płyty boczne, osłony gardła i krocza, duże naramienniki, płyty na udach i goleniach |
| `ranger` | służby mundurowe | granat | czapka służbowa, kamizelka z napisem, odznaką, krótkofalówką, pas z kaburą i kajdankami |
| `zlomiarz` | prowizoryczny | dżins, skóra, rdza | kask budowlany z latarką, skórzana kamizelka z przynitowanymi blachami z karoserii, ramiona z opon |
| `lowca` | prowizoryczny | brezent i skóra | kaptur z goglami spawalniczymi, kamizelka warstwowa z pasami na naboje, plecak z kocem i toporkiem |
| `tulacz` | startowy (najtańszy) | stara bluza, karton, taśma | wełniana czapka z łatą, bluza z kapturem z kartonem przyklejonym taśmą i przewiązanym sznurkiem, dresy z kartonowymi nakolannikami, trampki owinięte taśmą |
| `ghillie` | snajper | strój liściasty | kaptur, kurtka z rękawami, spodnie, buty i rękawice obsypane liśćmi i strzępami |

Hełmy i czapki zostawiają twarz odkrytą, żeby było widać skórkę gracza. Wszystkie elementy leżą w jednej „ramie gracza” (stopy y=-4, głowa 20–28, środek x=8 i z=8, przód = north, 1 jednostka = 1 piksel skóry), więc plugin stawia pięć wyświetlaczy w tym samym punkcie i każdy element ląduje na swoim miejscu.

Do sprawdzenia: Minecraft nie rysuje modeli 3D na pancerzu gracza, więc modele trzeba pokazać wyświetlaczami przedmiotu na graczu (jak zrzut w AXON-Structure) albo w menu/ekwipunku. Bonusy (prędkość, obrażenia) ustawia się po stronie serwera. Skala i przesunięcie na postaci mogą wymagać dostrojenia w grze.

![Zestawy pancerzy 1](podglady/pancerze-1.png)
![Zestawy pancerzy 2](podglady/pancerze-2.png)
![Zestawy prowizoryczne](podglady/pancerze-3.png)

## Bronie białe (modele 3D)

Dziesięć broni białych w czterech poziomach, każda jako pełny model 3D z teksturą 128×128 (szlifowana stal z rysami, słoje drewna, skóra, taśma, rdza, odpryski farby). Generator: `zrodla/gen_bronie_biale.py`, podgląd: `zrodla/preview_bronie_biale.py`, dopisanie do gotowego zipa: `zrodla/dodaj_bronie_biale.py`. Przedmiot `axon:<nazwa>` (komponent `item_model`), model `axon:block/<nazwa>`, tekstura `axon:item/<nazwa>`.

| Nazwa | Broń | Poziom |
|---|---|---|
| `rurka` | rurka z taśmą | startowa |
| `kij` | kij z gwoździami i drutem | startowa |
| `maczeta` | maczeta z brzeszczotu piły | startowa |
| `toporek` | toporek turystyczny | średnia |
| `noz` | nóż myśliwski | średnia |
| `lom` | łom | średnia |
| `kabar` | nóż bojowy KA-BAR | wojskowa |
| `saperka` | saperka z naostrzonymi krawędziami | wojskowa |
| `tomahawk` | tomahawk taktyczny | wojskowa |
| `palka` | pałka teleskopowa | służbowa |

Broń stoi w modelu pionowo (chwyt na dole). W 1. osobie jest obrócona płazem lekko do gracza, ostrze idzie w przód i w górę, a ostrze siekiery i toporka jest skierowane od gracza, a cała broń z jelcem mieści się w prawym dolnym rogu ekranu (wcześniej stała bokiem przy krawędzi i była ucięta). W 3. osobie obrót jak u miecza, chwyt w dłoni; w ekwipunku po skosie. Pozycje są w `DISPLAY` w `zrodla/gen_bronie_biale.py`, a w gotowych zipach i `modele/` zmienia się tylko blok `display`. Obrażenia, szybkość i przypisanie do przedmiotu ustawia się po stronie serwera.

![Bronie białe](podglady/bronie-biale.png)

## Historia

1. Pierwsza wersja trzech modeli; celowanie „zza kolby” (za mało czytelne).
2. Celowanie AK47 zza szczerbinki z przechyłem 2,5° – zaakceptowane w grze.
3. Zamknięta dziura przed magazynkiem AK47 (komora sięga do łoża jak prawdziwa przednia część komory zamkowej); M4A1-S dostał to samo celowanie co AK z otwartym przeziernikiem (w grze była czarna kolumna i zasłonięty widok).

4. Makarov PM (custom_model_data 53): nowy model z suwadłem, bezpiecznikiem po lewej, kurkiem, osłoną spustu i okładziną z bakelitu; celowanie zza szczerbinki.

5. Skiny premium: po 7 do AK47 (101–107), M4A1-S (111–117), Remingtona (121–127) i Makarova (131–137).
6. AWP (zielona kolba z otworem na kciuk, złożony bipod, luneta z krzyżem), MAC-10 (złożona kolba drutowa, nasada kurkowa na górze), M16A2 (rączka z przeziernikiem A2, okrągłe łoże z żeberkami), SKS-45 (złożony bagnet pod lufą, stały magazynek, drewniana kolba z opadem).

7. Skiny premium AWP, M16, MAC-10 i SKS (141–177).
8. Dziesięć nowych broni: Desert Eagle (stal nierdzewna, gumowa okładzina), SW1911 (oksydowany z drewnianymi okładzinami), P30 (polimer), MP5 (muszka w pierścieniu, kolba A2), Uzi, SG 553 (pomarańczowy magazynek, ażurowa kolba), FAMAS F1 (rączka z celownikami, złożony bipod), Dragunov SVD (luneta PSO, kolba z otworem na kciuk), Kar98k, SPAS-12 (osłona z otworami, kolba złożona wzdłuż boku), każda z 7 skinami (181–277). Jedna paczka na wszystkie wersje 1.21.x.

9. Poprawione celowanie Kar98k (ucięta komora) i SPAS-12 (prawdziwa szczerbinka i muszka zamiast widoku z daleka).

Do sprawdzenia w grze: celowanie broni z punktu 8 (zwłaszcza widok przez lunetę Dragunova).

## Katalogi

- `QualityArmory-21-axon.zip` – gotowa paczka.
- `modele/` – wygenerowane modele i tekstury (to samo co w zipie).
- `podglady/` – podglądy i porównania ze starymi modelami (`<broń>-skiny.png` – skiny danej broni).
- `serwer/attachments/` – pliki skinów do configu QualityArmory.
- `zrodla/` – generator broni (`gen.py`), reaktora (`gen_reactor.py`) i modeli AxonCore (`gen_axoncore.py` z pakietem `axoncore/`), renderer podglądów (`render.py`, `preview.py`), dopasowanie celowania (`tune_ads.py`), szukanie dziur (`gaps.py`) i budowanie zipa (`build_pack.py`).

Przebudowa: pobierz oryginał `https://github.com/ZombieStriker/QualityArmory-Resourcepack/releases/download/latest/QualityArmory-21.zip`, rozpakuj go do `/tmp/qa/pack` i zapisz zip jako `/tmp/qa/QA21.zip` (albo podaj ścieżkę jako argument `build_pack.py`), potem w `zrodla/`: `python3 gen.py && python3 gen_zrzut.py && python3 gen_rekwizyty.py && python3 gen_meble.py && python3 gen_auta.py && python3 gen_pancerze.py && python3 gen_bronie_biale.py && python3 gen_axoncore.py && python3 preview.py && python3 preview.py skiny-ak47 skiny-deagle (itd.) && python3 build_pack.py`. `gen.py makarov` generuje tylko wybraną broń. Opis paczki bierze się z `zrodla/pack.mcmeta`. Remington w `modele/` różni się od świeżo wygenerowanego tylko zapisem PNG i liczb, więc przy budowaniu można skopiować go z `modele/` do `zrodla/build/`. Skrypty mogą wymagać poprawienia ścieżek wyjściowych.


## Podmiana modeli broni w gotowych zipach

Po `python3 zrodla/gen.py` (można równolegle: `gen.py ak47 awp ...`) `python3 zrodla/podmien_bronie.py` wstawia nowe modele i tekstury wszystkich broni i skinów do trzech zipów w katalogu głównym, waliduje je i uruchamia `sprawdz_paczke.py`. Numery `custom_model_data`, skiny, ADS i pozycje w ręce nie zmieniają się.

## Narzędzia i bronie białe: nowy silnik (`zrodla/gen_narzedzia.py`)

Narzędzia vanilla (drewniane i kamienne), narzędzia Axon (`steel_*`, `hardened_*`) i dziesięć broni białych mają nowe modele (45–55 elementów na narzędzie, 25–55 na broń) z własną teksturą 256×256 na model, malowaną tym samym silnikiem co bronie palne z `gen.py`: równa gęstość pikseli na każdej ścianie, ambient occlusion w załamaniach, wytarte krawędzie. Stare modele rozciągały jeden kafelek na całą ścianę, stąd rozmyty wygląd. Klimat: lekko zardzewiała stal (plamy, wżery), wyschnięte spękane drewno, wytarta skóra i sznur, odprysnięta farba, odłupany kamień. Narzędzia leżą w tych samych współrzędnych co wcześniej (obrót -45°), więc pozycje w ręce i w slocie się nie zmieniają, a bronie białe stoją pionowo jak dotąd. Bez żadnych napisów na modelach. Tekstury narzędzi: `axon:item/narz_<nazwa>`.

Uruchomienie: `python3 zrodla/gen_narzedzia.py [nazwa ...]` (zapis do `zrodla/build/`), potem `python3 zrodla/podmien_narzedzia.py` wstawia je do trzech zipów i uruchamia `sprawdz_paczke.py`. `gen_axoncore.py` bierze modele narzędzi z `build/`, a `gen_bronie_biale.py` woła teraz `gen_narzedzia.py`. Podgląd: `zrodla/preview_narzedzia.py wyjscie.png model ...`.

![Narzędzia i bronie białe](podglady/narzedzia-bronie-biale-8.png)

## Wyposażenie: granaty, mina, apteczka, torba z amunicją, kanister

`zrodla/gen_przedmioty.py` (silnik z `gen_narzedzia.py`) robi od nowa dziewięć modeli `qualityarmory:misc/*`: `grenade`, `smokegrenade`, `incendarygrenade`, `flashbang`, `molotov`, `proxymine`, `medkit`, `ammobag`, `fueltank`. Każdy ma własną teksturę 256×256 (`qualityarmory:axon/misc_<nazwa>`), a układ `display` jest ten sam co w oryginale (`zrodla/display_misc.json`), więc pozycje w ręce i na ziemi się nie zmieniają. Uruchomienie: `python3 zrodla/gen_przedmioty.py`, potem `python3 zrodla/podmien_przedmioty.py` (podmienia modele i dopisuje tekstury w trzech zipach, sprawdza paczkę). Gotowe pliki są w `modele/misc/`, podgląd w `podglady/przedmioty-wyposazenie.png`.

Dziesiąty model to ładunek `c4` (trzy kostki w oliwkowej folii, taśma, zegar z czerwonym wyświetlaczem i kable). Leży płasko, spodem na y = 0, więc AxonGuns przykleja go do ściany obróconego spodem do bloku.

### Materiały wybuchowe AxonGuns (`axon:wybuchowy_<id>`)

`gen_axonguns.py` (`WYBUCHOWE`) dopisuje definicje przedmiotów `assets/axon/items/wybuchowy_<id>.json` dla `wybuchowe.yml` z AxonGuns. Granat to `grenade`, granat zapalający `incendarygrenade`, mołotow `molotov`, granat dymny `smokegrenade`, flashbang `flashbang`, C4 `c4`, a mina `proxymine`. Do tego czcionka `axon:blysk` z ośmioma białymi znakami `\ue100`-`\ue107` (po 64×16 px, skalowane do wysokości 256), gdzie kolejny znak to mocniejszy błysk. Flashbang wysyła znak jako tytuł: bez shaderów ekran robi się biały i gaśnie, a z shaderami `axonFlashVertex`/`axonFlash` w `rendertype_text` rozciągają go na cały ekran i rysują czystą biel, potem ciepłą poświatę i winietę, która gaśnie od brzegów. Siłę błysku shader czyta z alfy pierwszych dwóch pikseli glifu (240 + siła, obok 239), więc bez shaderów nic nie widać.

Granatnik M79 (`gen.py: build_m79`, custom_model_data 92 na kuszy, poza jak w Remingtonie) to gruba lufa 40 mm z otworem, składany celownik, drewniane łoże i kolba z gumową stopką. Dopisuje go `dodaj_bronie_tanie.py` razem z tanimi broniami.

## System zdrowia: przedmioty medyczne i sylwetka gracza

Serca gracza na pasku zdrowia są schowane (puste sprite'y `gui/sprites/hud/heart/*`, `zrodla/axoncore/serca.py`).
HP pokazuje kafel zdrowia AxonScoreboard 1.8.1+ (sylwetka z częściami ciała z Axon-items). Serca wierzchowca zostają.

Przedmioty medyczne Axon-items (`zrodla/gen_medyczne.py`, silnik z `gen_narzedzia.py`): `axon:bandage` (bandaż),
`axon:tourniquet` (opaska uciskowa), `axon:first_aid_kit` (apteczka mała), `axon:military_medkit` (apteczka
wojskowa), `axon:splint` (szyna), `axon:painkillers` (środki przeciwbólowe), `axon:surgical_kit` (zestaw
chirurgiczny). Modele 3D `axon:block/<nazwa>` z teksturą `axon:item/med_<nazwa>` 256×256, wyśrodkowane w kratce,
ze wspólnym układem w ręce, na ziemi i w ekwipunku. Podgląd: `podglady/zdrowie-przedmioty.png`.

Sylwetka gracza do panelu HUD AxonScoreboard i okna „Zdrowie” (`zrodla/axoncore/zdrowie.py`): obrys U+EE00
i 7 części U+EE01–U+EE07 (głowa, klatka, brzuch, lewa ręka, prawa ręka, lewa noga, prawa noga), w kształcie gracza z Minecrafta
(16 × 32 px, gładka bez skina, plus 1 px obrysu, znak 18 × 34 px GUI, tekstura 72 × 136),
biała do barwienia kolorem tekstu; ikonki stanów 8 × 8 U+EE10–U+EE15 (krwawienie,
mocne krwawienie, złamanie, ból, szyna, środki przeciwbólowe). Są w `minecraft:default` i w czcionce panelu
`axon:hud`; w tej drugiej na końcu listy znaków, więc numery znaków, które zna starszy AxonScoreboard, się nie
zmieniają (AxonScoreboard 1.8 ma je w `hud_znaki.txt`). Podgląd: `podglady/zdrowie-sylwetka.png`.

Dopisanie do gotowych zipów: `python3 zrodla/gen_medyczne.py && python3 zrodla/dodaj_zdrowie.py` (pisze też
od nowa `default.json` i `hud.json` z generatora tablicy). Pełna przebudowa: `gen_axoncore.pliki()` bierze
przedmioty z `build/`.

## Jedzenie AxonCore

Własne potrawy Axon-items (`zrodla/gen_jedzenie.py`, silnik z `gen_narzedzia.py`, układ jak przedmioty medyczne): `axon:konserwa` (konserwa turystyczna), `axon:bigos` (bigos w słoiku), `axon:pierogi` (talerz pierogów), `axon:suchary` (paczka sucharów wojskowych), `axon:konfitura` (słoik konfitury). Modele 3D `axon:block/<nazwa>` z teksturą `axon:item/jedz_<nazwa>` 256×256. Słoiki nie mają pełnej szklanej ścianki, tylko dno, ramię i odblaski, więc widać zawartość. Podgląd: `podglady/jedzenie.png`.

Dopisanie do gotowych zipów: `python3 zrodla/gen_jedzenie.py && python3 zrodla/dodaj_jedzenie.py` (kopiuje też pliki do `modele/axoncore/`). Pełna przebudowa: `gen_axoncore.pliki()` bierze je z `build/`.

## Beczki i skrzynie: nowy silnik

`zrodla/gen_pojemniki.py` (silnik z `gen_narzedzia.py`) zastępuje beczki i skrzynie z `axoncore/barrels.py` i `crates.py`. Beczki są teraz okrągłe (stopniowany okrąg z pasów, żebra, kołnierze, wieko z korkami), a rozbite mają poszarpany brzeg, łup i wieko obok. Skrzynie to drewniana, narzędziowa, szafka medyczna, karton z puszkami, wojskowa i elitarna, każda z własną teksturą 256×256 (`axon:item/poj_<nazwa>`). Beczka i otwarta beczka z Minecrafta używają tych samych modeli (tekstury w `axon:block/vanilla/poj_*`). Uruchomienie: `python3 zrodla/gen_pojemniki.py`, potem `python3 zrodla/podmien_pojemniki.py` (podmienia trzy zipy i sprawdza paczkę). `gen_axoncore.py` dopisuje te pliki do swojego wyniku. Drewno w narzędziach ma teraz poprawnie ułożone włókna (wzdłuż osi elementu). Podglądy: `podglady/axoncore-beczki.png`, `podglady/axoncore-skrzynie.png`.

## Pancerze na graczu: płaskie warstwy (`axon:<zestaw>`)

Modele 3D pancerzy (`axon:<zestaw>_<element>`) służą w ekwipunku, w ręce i na ziemi. Na postaci gracza Minecraft rysuje tylko płaskie warstwy pancerza, które animują się razem z modelem gracza i zawsze się z nim pokrywają. Dlatego każdy zestaw ma też własną warstwę:

- `assets/axon/equipment/<zestaw>.json` (format 1.21.4+, warstwy `humanoid` i `humanoid_leggings` z tekstury `axon:<zestaw>`),
- `assets/axon/textures/entity/equipment/humanoid/<zestaw>.png` (hełm, kamizelka z naramiennikami i rękawicami, buty),
- `assets/axon/textures/entity/equipment/humanoid_leggings/<zestaw>.png` (spodnie i pas).

Tekstury mają 256×128 (czterokrotność vanilla 64×32). Zestawy: cien, lis, legion, bastion, ranger, ghillie, zlomiarz, lowca, tulacz. Kamizelka zakrywa tułów, ale ramiona mają skórkę gracza z naramiennikiem u góry i rękawicą na dole, a twarz jest odkryta. Przedmiot dostaje tę warstwę przez komponent `equippable` z `asset_id: axon:<zestaw>` (robi to plugin AxonArmor). Generator: `zrodla/gen_warstwy.py` (podgląd: `podglady/pancerze-warstwy.png`), dopisanie do gotowych zipów: `zrodla/dodaj_warstwy.py`, pełna przebudowa `build_pack.py` też je uwzględnia.

## Plakietki rang przy nicku (`zrodla/axoncore/rangi.py`)

Pikselowe plakietki rang (żeton z ikoną i tabliczka z nazwą) jako znaki czcionki `minecraft:default`, po jednym znaku na rangę, więc prefix w LuckPerms to sam znak i spacja; EssentialsChat (`{PREFIX}`), lista graczy i nametagi TAB pokazują go bez zmian w pluginach. Znak ma wysokość 9 i ascent 8 (mieści się w wierszu czatu), obrazki są w potrójnej rozdzielczości (27 px = 9 px GUI).

| Znak | Plik | Napis |
|---|---|---|
| U+EC00 | `wlasciciel` | WŁAŚCICIEL |
| U+EC01 | `moderator` | MOD |
| U+EC02 | `pomocnik` | POMOCNIK |
| U+EC03 | `elita` | ELITA |
| U+EC04 | `vip` | VIP |
| U+EC05 | `gracz` | OCALAŁY |

Zakres U+EC00–U+EC1F jest zarezerwowany na plakietki. Nowa ranga: wpis w `RANGI` (znak, napis, ikona, kolory), ikona 10×10 kropek w `ICONS`. Znaki trafiają do tego samego `default.json` co tablica (`tablica.pliki()`), więc `build_pack.py` i `dodaj_tablice.py` biorą je same. Podgląd: `python3 zrodla/preview_rangi.py` → `podglady/rangi-czat.png`.

## Bloki bazowe AxonPlot (P1–P5) i Młotek budowlany

`zrodla/gen_bloki_bazowe.py` (wołany z `build_pack.py` i `buduj_1_21_11.py`; sam z siebie łata podane zipy) dodaje:
- `assets/minecraft/blockstates/mushroom_stem.json`: trzon grzyba z układem ścian 1–5 (bity: góra 1, dół 2, północ 4, południe 8, wschód 16, zachód 32) to bloki bazowe `axon:block/blok_p1` … `blok_p5`. Pozostałe układy wyglądają jak w vanilli (strona z bitem to kora trzonu, bez bitu wnętrze grzyba, modele `axon:block/trzon/<maska>`), więc naturalne trzony się nie zmieniają.
- tekstury 32×32 `axon:block/blok_bazowy/p1` … `p5` (`zrodla/tekstury_bloki_bazowe.py`, numpy: render 128×128 z mapy wysokości z oświetleniem i połyskiem metalu, zmniejszony do 32×32): styl surowy (szkielet z gałęzi, mur z polnego kamienia, zardzewiała blacha falista, spawana stal z nitami, ciężki pancerz z włazem); w pliku zostają też wcześniejsze wersje,
- przedmioty `axon:blok_p1` … `axon:blok_p5` i `axon:mlotek_budowlany` (model 3D młotka) dla komponentu `item_model` (AxonPlot `base-blocks.tiers.<n>.item-model` i `base-blocks.hammer.item-model`).

Podgląd: `python3 zrodla/gen_bloki_bazowe.py --podglad` → `podglady/bloki-bazowe.png`.
