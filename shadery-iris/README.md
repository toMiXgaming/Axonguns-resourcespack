# AXON Shaders (Iris)

Własny shaderpack serwera AXON, napisany od zera (nie przeróbka Photona). Opis efektów i instalacji:
[AXON-Shaders/README-AXON.txt](AXON-Shaders/README-AXON.txt).

- `AXON-Shaders/shaders/` – źródła shaderów; `lib/settings.glsl` to wszystkie opcje menu, profile Low/Medium/High
  są w `shaders.properties`, nazwy po polsku w `lang/pl_PL.lang`.
- `buduj_axon_shaders.py` – przenosi `rendertype_text.vsh/.fsh` z `zrodla/shadery` (napisy, minimapa, okna AXON)
  do `lib/axon/` jako funkcje, tworzy `gbuffers_entities_translucent` i pakuje zip. `lib/axon/` jest generowany,
  nie ma go w repo. Uruchamiaj po każdej zmianie shadera napisów w paczce:

```
python3 shadery-iris/buduj_axon_shaders.py shadery-iris/AXON-Shaders zrodla/shadery AXON-Shaders.zip
```

Czerwone niebo rajdu włącza sygnał z AxonScoreboard 1.9.1+ (czas gracza przesunięty o 1 000 000 dni).
