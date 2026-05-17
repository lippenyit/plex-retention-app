Ezt a projektet egy  **Plex Retention Manager** konténernek specifikálnám: egy önálló szolgáltatás, ami Plex API-n keresztül olvassa a könyvtárakat, szabályok alapján kijelöli a törölhető filmeket, majd biztonságos módon töröl vagy karanténba mozgat.

## Plex Retention Manager – szöveges specifikáció

A rendszer célja, hogy a Plex szerveren lévő, ideiglenes tárolásra szánt filmes könyvtárakból automatikusan eltávolítsa azokat a filmeket, amelyeket a felhasználó már megnézett, és a megnézés óta eltelt egy beállított megőrzési idő.

A rendszer kizárólag a felhasználó által kijelölt Plex könyvtárakon fusson. Alapértelmezetten semmilyen könyvtár ne legyen aktív, tehát az admin felületen külön be kelljen kapcsolni, hogy melyik library tartozik a retention szabály alá.

A törlési logika alapja a Plex watched státusza legyen. Egy film csak akkor válhat törölhetővé, ha a Plex szerint megnézett állapotban van. A megőrzési idő kezdete ne a bekerülés dátuma legyen, hanem a tényleges megnézés dátuma, vagyis a Plex `viewedAt` / utolsó lejátszási dátum mezője. Az alapértelmezett megőrzési idő **30 nap** legyen. Ez könyvtáranként külön állítható legyen, tehát például egy “4K Temp Movies” könyvtárnál lehet 14 nap, egy “Letöltött filmek” könyvtárnál pedig 30 vagy 60 nap.

Fontos szabály, hogy **watchlisten lévő filmet soha ne töröljön**. Ha egy film szerepel a Plex watchlisten, akkor az retention szempontból védett elemnek számítson, még akkor is, ha watched státuszú és már lejárt volna a megőrzési ideje. Ez a szabály legyen globális biztonsági szabály, amelyet csak külön, veszélyesnek jelölt haladó beállításban lehessen kikapcsolni, de az alapértelmezett működés szerint mindig aktív legyen.

A rendszer vegye figyelembe a film bekerülési dátumát is, de csak másodlagos biztonsági feltételként. Például legyen beállítható egy minimális “ne töröljön frissen bekerült filmet” időablak, alapértelmezetten 1 vagy 2 nap. Ez azért hasznos, mert hibás Plex státusz, importált watched állapot vagy migráció esetén ne töröljön azonnal frissen bekerült tartalmat.

## Admin felület

A konténer rendelkezzen webes admin felülettel. Az admin felület lokális hálózaton legyen elérhető, például `http://nas-ip:port` címen, opcionálisan reverse proxy mögött HTTPS-sel.

Az admin felületen legyen egy Plex kapcsolat beállítási rész, ahol megadható:

```text
Plex server URL
Plex token
Kapcsolat tesztelése
Aktuális Plex szerver neve
Elérhető Plex könyvtárak listája
```

A könyvtárak listájában minden Plex library külön sorban jelenjen meg. Látszódjon a library neve, típusa, Plex azonosítója, az elemek száma, és hogy a retention aktív-e rá. Minden könyvtárnál külön lehessen beállítani:

```text
Retention engedélyezve / tiltva
Megőrzési idő watched után, napokban
Alapértelmezett érték: 30 nap
Dry-run mód
Karantén mód
Végleges törlés engedélyezése
Watchlist védelem engedélyezve
Minimális kor addedAt alapján
Futtatási gyakoriság
```

A futtatási gyakoriság globálisan és könyvtáranként is állítható legyen. Egyszerű admin felületen elég ilyen választó:

```text
6 óránként
12 óránként
Naponta
Hetente
Egyedi cron kifejezés
```

Alapértelmezett futtatás: **naponta egyszer**.

Legyen kézi futtatás gomb is:

```text
Scan now
Dry-run now
Apply retention now
```

A “Dry-run now” csak listázza, mit törölne. Az “Apply retention now” csak akkor legyen elérhető, ha az adott könyvtárnál a dry-run mód ki van kapcsolva, vagy ha az admin külön megerősíti a műveletet.

## Törlési szabályok

Egy film akkor jelölhető törölhetőnek, ha az összes alábbi feltétel teljesül:

```text
A film olyan Plex movie libraryben van, amelyre aktív a retention.
A film watched státuszú.
Van ismert utolsó megnézési dátuma.
Az utolsó megnézés óta eltelt legalább a beállított retention idő.
A film nincs watchlisten.
A film nem védett / pinned / excluded állapotú.
A film fájljai engedélyezett fájlrendszer útvonal alatt vannak.
A film nem frissen került be, ha aktív a minimális addedAt korlát.
```

A “watchlist védelem” különösen fontos: ha a film watchlisten van, akkor a rendszer a státuszától függetlenül hagyja békén, és a logban jelenítse meg, hogy:

```text
Skipped: item is on watchlist
```

Legyen manuális kivétellista is. Az admin felületen egy-egy filmre lehessen rányomni, hogy:

```text
Never delete
Ignore once
Delete after next scan
```

A `Never delete` állapot legyen saját belső adatbázisban tárolva, mert nem biztos, hogy ezt érdemes Plex metadata mezőbe visszaírni.

## Biztonságos törlési modell

A rendszer alapértelmezésben ne töröljön azonnal véglegesen. Az ajánlott alapértelmezett mód:

```text
Dry-run: bekapcsolva
Quarantine: bekapcsolva
Permanent delete: kikapcsolva
```

A karantén mód azt jelentse, hogy a fájlok először egy kijelölt mappába kerülnek, például:

```text
/volume1/video/_plex_retention_quarantine/
```

A karanténban lévő fájlok külön megőrzési idővel rendelkezzenek, például alapértelmezetten 7 nap. Csak ezután törlődjenek véglegesen. Az admin felületen legyen külön oldal a karantén tartalmának megtekintésére és kézi visszaállítására.

A fájlrendszer törlés csak explicit engedélyezett gyökérkönyvtárak alatt történhessen. Ez kritikus biztonsági szabály. Például ha az admin csak ezt engedélyezi:

```text
/volume1/video/4k_temp_movies
```

akkor a rendszer semmilyen körülmények között ne törölhessen innen kívül eső fájlt, még akkor sem, ha a Plex API szerint az adott movie itemhez tartozik.

## Admin dashboard

A főoldalon legyen egy áttekintő dashboard:

```text
Plex kapcsolat állapota
Aktív retention könyvtárak száma
Legutóbbi futás ideje
Következő futás ideje
Dry-run módban jelölt filmek száma
Karanténban lévő fájlok száma és mérete
Várható felszabadítható tárhely
Legutóbb törölt / mozgatott filmek
Legutóbbi hibák
```

Legyen külön “Candidates” nézet, ahol a rendszer megmutatja, hogy jelenleg mely filmek lennének törölhetők. Itt látszódjon:

```text
Film címe
Év
Plex library
Fájlútvonal
Fájlméret
AddedAt
ViewedAt
Retention lejárat dátuma
Watchlist státusz
Döntés: törölhető / kihagyva / védett / hibás
Indoklás
```

Ez azért fontos, mert nem elég, hogy “nem törlöm”; látni kell, hogy **miért nem**. Például:

```text
Skipped: not watched
Skipped: watched only 12 days ago
Skipped: on watchlist
Skipped: outside allowed path
Skipped: no viewedAt date
Skipped: library retention disabled
```

## Felhasználókezelés és watched state

A rendszernek kezelnie kell, hogy a Plex watched státusz felhasználófüggő lehet. Az admin felületen legyen beállítható, hogy melyik Plex user alapján döntsön.

Lehetséges működési módok:

```text
Owner user watched state alapján
Egy kiválasztott Plex user alapján
Bármelyik kiválasztott user megnézte
Minden kiválasztott user megnézte
```

Alapértelmezettként valószínűleg elég az owner user / token szerinti watched state. Családi használatnál viszont a “minden kiválasztott user megnézte” lenne a biztonságosabb.

A watchlist ellenőrzésnél is tisztázni kell, hogy melyik user watchlistjét nézi. Alapértelmezésben az adott tokenhez tartozó user watchlistje legyen mérvadó. Haladó módban több user watchlistje is figyelembe vehető: ha bármelyik kiválasztott user watchlistjén szerepel a film, akkor ne törlődjön.

## Naplózás

A rendszer minden futásról készítsen részletes logot. A logban szerepeljen:

```text
Futtatás kezdete és vége
Érintett Plex könyvtárak
Átvizsgált filmek száma
Törlésre jelölt filmek száma
Kihagyott filmek száma ok szerinti bontásban
Karanténba mozgatott fájlok
Véglegesen törölt fájlok
Plex scan / trash empty műveletek eredménye
Hibák
```

Az admin felületen legyen “Run history” oldal, ahol a korábbi futások visszanézhetők.

## Plex frissítés törlés után

Miután a rendszer fájlt mozgatott vagy törölt, opcionálisan kérjen Plex library scant. Ez könyvtáranként beállítható legyen:

```text
Ne csináljon semmit
Library scan törlés után
Library scan + empty trash
```

Alapértelmezetten én ezt választanám:

```text
Library scan törlés után: bekapcsolva
Empty trash automatikusan: kikapcsolva
```

Az `empty trash` veszélyesebb, mert ha valami hálózati/mount probléma miatt ideiglenesen eltűnik egy könyvtár, akkor tömegesen törölhet metadata elemeket a Plexből. Ezt csak akkor kapcsolnám be, ha a rendszer már stabilan működik.

## Konfiguráció

A konténer konfigurációja tárolódjon egy saját config könyvtárban:

```text
/config
```

Ebben legyen:

```text
settings database
run history
manual exclusions
quarantine metadata
application logs
```

A média könyvtárakat külön mountként kapja meg a konténer, lehetőleg csak azokat, amelyeket kezelnie kell.

Példa logikai volume modell:

```text
/config                                  - írható
/media/4k_temp_movies                    - írható, retention alatt
/media/downloaded_movies                 - opcionálisan írható
/quarantine                              - írható
```

Ne legyen olyan működés, hogy a konténer megkapja az egész `/volume1`-et írhatóként. Az túl nagy lábon lövési felület.

## Alapértelmezett beállítások

A javasolt default profil:

```text
Retention days after watched: 30
Run frequency: daily
Dry-run: enabled
Quarantine: enabled
Quarantine retention: 7 days
Permanent delete: disabled
Watchlist protection: enabled
Minimum added age: 2 days
Auto Plex scan: enabled
Auto empty trash: disabled
Allowed libraries: none selected by default
Allowed paths: none selected by default
```

## Rövid működési példa

Egy film bekerül a `4K Temp Movies` könyvtárba május 1-jén. Megnézed május 5-én. A retention 30 nap. Ha nincs watchlisten, akkor június 4. után jelölhető törlésre. Ha karantén mód aktív, akkor először csak átkerül a karanténba. Ha 7 napig nem állítod vissza, akkor törlődik véglegesen.

Ha viszont ugyanaz a film watchlisten van, akkor a rendszer ezt írja:

```text
Skipped: item is on watchlist
```

és nem nyúl hozzá, még akkor sem, ha már régen meg lett nézve.

Szerintem ez így már nem csak egy takarító script, hanem egy elég korrekt kis “Plex storage lifecycle” konténer specifikáció. Pont az a lényeg, hogy a törlés ne okosnak tűnő, de vak automatika legyen, hanem magyarázható, visszafordítható és könyvtáranként szabályozható folyamat.
