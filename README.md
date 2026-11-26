# Digiprojekti – RTS-peliprototyyppi ("Kasvatus ja puolustus")

Pienimuotoinen reaaliaikaisen strategiapelin (RTS) prototyyppi, joka on toteutettu Pythonilla ja Pygame-kirjastolla. Tavoitteena on matalan kynnyksen ja nopeatempoinen strategiapeli ilman raskasta mikromanagerointia.

## Nykyinen versio (v0.3)

* **Yksiköiden valinta ja laatikkovalinta:** Yksiköitä voi valita klikkaamalla tai maalaamalla useamman kerralla hiiren vasemmalla painikkeella.
* **Liikkuminen ja käskyjen säilyminen:** Valitut yksiköt voi ohjata kohteeseen vasemmalla tai oikealla hiiren painikkeella. **ESC**-näppäin poistaa valinnan, mutta yksiköt jatkavat annettua liikkumiskäskyä ja keräävät mineraaleja matkalla.
* **Yksikkötyypit ja aseet:** Pelissä on sekä miekka-taistelijoita (`melee`) että jousiampujia (`ranged`) sekä omilla että vihollispuolella. Yksiköillä on omat miekat ja jousipyssyt, jotka suuntautuvat liikkeen ja hyökkäyksen mukaan, ja tyypit erottuvat myös väreiltään.
* **Taistelu ja vihollisten perus-AI:** Valitut yksiköt voivat hyökätä klikkaamalla vihollista tai iskeä automaattisesti kantamalla. Viholliset havaitsevat lähimmät omat yksiköt, liikkuvat kohti ja hyökkäävät. Vaurioituneille yksiköille piirtyy HP-palkki, ja tuhotut yksiköt poistuvat kentältä.
* **Yksiköiden törmäys:** Kaikki yksiköt työntävät toisiaan erilleen menon aikana eivätkä mene päällekkäin tai ulos kentältä.
* **Resurssien kerääminen:** Yksiköt keräävät vihreitä mineraaleja automaattisesti kulkiessaan niiden yli, ja määrä näkyy laskurissa ruudun yläkulmassa. **Huom:** Mineraaleilla ei ole vielä käyttöä nykyisessä versiossa.

---

## Käyttöönotto ja ajaminen

### Esivaatimukset
* Python 3
* Pygame-kirjasto

### Asennus ja käynnistys

1. Asenna Pygame, jos se puuttuu:
   ```bash
   pip install pygame

### Pelin ajaminen:
   python Projekti.py