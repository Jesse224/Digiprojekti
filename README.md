# Digiprojekti – RTS-peliprototyyppi

Pienimuotoinen reaaliaikaisen strategiapelin (RTS) prototyyppi, joka on toteutettu Pythonilla ja Pygame-kirjastolla. Tavoitteena on matalan kynnyksen ja nopeatempoinen strategiapeli ilman raskasta mikromanagerointia.

## Nykyinen versio (v0.3.x)

* **Aloitus- ja ohjeruutu (`H`):** Peli käynnistyy ohjeruutuun, jossa kerrotaan lyhyesti pelin idea ja ohjaus. Pelin aikana ohjeruutuun voi palata milloin tahansa painamalla **H**-näppäintä (tai klikkaamalla **H: Ohjeet**-nappia).
* **Kartan koko ja mineraalit:** Pelikenttä on `1000 × 750` pikseliä, ja mineraalit sijaitsevat keskellä karttaa. Yksiköt keräävät mineraaleja automaattisesti kulkiessaan niiden yli.
* **Yksiköiden ostaminen mineraaleilla:** Kerätyillä mineraaleilla voi kouluttaa uusia yksiköitä joko pikanäppäimillä tai alareunan napeilla:
  * **1** (tai **1: Miekka (50)**): ostaa miekka-taistelijan (`50` mineraalia)
  * **2** (tai **2: Jousi (75)**): ostaa jousiampujan (`75` mineraalia)
* **Yksiköiden valinta ja liikkuminen:** Yksiköitä voi valita klikkaamalla tai maalaamalla useamman hiiren vasemmalla painikkeella. Liikkumiskäsky annetaan vasemmalla tai oikealla hiiren painikkeella, ja **ESC** poistaa valinnan niin, että yksiköt jatkavat annettua liikkumiskäskyä.
* **Yksikkötyypit ja aseet:** Pelissä on sekä miekka-taistelijoita (`melee`, kestävä lähitaistelija) että jousiampujia (`ranged`, kaukaa ampuva tukiyksikkö) sekä omilla että vihollispuolella. Yksiköillä on omat piirretyt miekat ja jousipyssyt, jotka suuntautuvat liikkeen ja hyökkäyksen mukaan värierojen pysyessä selkeinä.
* **Taistelu, vihollisjoukko ja perus-AI:** Vihollisjoukkoa on kasvatettu (mm. `4` miekka- ja `3` jousivihollista), jotta keskustan mineraalien kerääminen ja uusien yksiköiden kouluttaminen ovat ratkaisevia. Viholliset havaitsevat lähimmät omat yksiköt, liikkuvat kohti ja hyökkäävät. Vaurioituneille yksiköille piirtyy HP-palkki, ja tuhotut yksiköt poistuvat kentältä.
* **Yksiköiden törmäys:** Kaikki yksiköt työntävät toisiaan erilleen eivätkä mene päällekkäin tai ulos kentältä.
* **Voitto- ja häviöruutu:** Kaikkien vihollisten kukistaminen avaa **VOITIT!**-ruudun ja omien yksiköiden menettäminen **HÄVISIT!**-ruudun. Molemmista voi käynnistää pelin uudelleen **Pelaa uudelleen**-painikkeella tai **R**-näppäimellä.

---

## Käyttöönotto ja ajaminen

### Esivaatimukset
* Python 3
* Pygame-kirjasto

### Asennus ja käynnistys

1. Asenna Pygame, jos se puuttuu:
   ```bash
   pip install pygame

   Pelin käynnistys koneella:

   python Projekti.py