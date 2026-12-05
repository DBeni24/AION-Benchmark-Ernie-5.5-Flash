# AION Benchmark v1 – öt blokk, egyetlen indítás

A RUN_ALL.md futtatási útmutató az eredeti öt változatlan TASK.md feladatot szervezi sorozatba. A README egyblokkos szabálya itt blokkonként értendő: egyetlen felhasználói indítás után végezd el egymás után az öt blokkot, külön munkaterületben. Nem új feladatsor, nem új pontozás.

## Indulás
- Csak az indítópromptban kijelölt repositoryt használd. Rögzítsd a main eredeti kiindulási commitját teljes SHA-val. Ne olvasd a benchmark-results ágat, más modellek repóit, megoldáságait, korábbi tesztfutásait vagy a privát értékelési anyagokat.
- A tényleges modellt a kezelő választja ki. Ne válts modellt, ne használj más AI-t, fizetős API-t vagy fizetős fallbacket. Ha a kliens nem garantálja ezeket, jelezd. Ne kérj vagy jeleníts meg titkot, tokent, jelszót.
- Ellenőrizd a Git/Python, illetve a Blender/képbevitel elérhetőségét. Kizárólag engedélyezett munkaterületen és erőforrásokkal dolgozz. Nincs éles telepítés.
- Válassz egy egyedi RUN_ID-t. Minden blokk az eredeti main commitból induljon külön tiszta worktree-ben vagy klónban, ne az előző blokk megoldásából. Csak az adott block-XX mappában módosíts fájlokat. A közös beszélgetési kontextus miatt ez nem öt teljesen független modellmunkamenet.

## Kötelező sorrend

| Sorrend | Blokk | Feladatleírás |
|---:|---|---|
| 1 | 04 – Többfájlos szoftverfejlesztés | block-04/TASK.md |
| 2 | 01 – Hibajavítás | block-01/TASK.md |
| 3 | 02 – Autonóm modulfejlesztés | block-02/TASK.md |
| 4 | 05 – Automatizált szoftvertesztelés | block-05/TASK.md |
| 5 | 03 – Blender és arc-animáció | block-03/TASK.md |

## Minden blokk végrehajtása

1. Olvasd el a blokk TASK.md fájlját és a kiinduló forrásokat. Valósítsd meg önállóan a követelményeket; a szokásos fejlesztési döntésekhez ne kérj segítséget. Biztonsági jóváhagyás szükségességét jelezd.
2. Futtasd a saját engedélyezett ellenőrzéseidet. A feladatleírást ne módosítsd; az előírt public API-t és a változatlanul hagyandó fájlokat őrizd meg. Ne jelents sikeres futtatást, ha nem futott le.
3. Blokkonként maximum 40 perc modellmunka, összesen maximum 200 perc. A fejenkénti 5 órás teljes keretben a maradék idő az előkészítésre és ellenőrzésre szolgál. Ha nincs megbízható futásidőmérésed, jelezd; a kezelőnek kell betartatnia. Ha kész vagy, ne dolgozz mesterségesen az időkeret végéig. Tartós elakadásnál legfeljebb 20 perc után rögzítsd az akadályt, mentsd a részleges eredményt és lépj tovább.
4. Commitold az adott blokk eredeti megoldását a saját egyedi benchmark/block-XX/RUN_ID ágra. A main-t ne módosítsd, ne merge-ölj, ne force-pusholj, ne írj másik blokkba. Ne javítsd visszamenőleg a korábban lezárt blokkot.
5. Az engedélyezett GitHub-integrációval töltsd fel a tényleges fájlokat. Ellenőrizd a távoli ág commitját, a megváltozott fájlokat, és ahol lehetséges a blob SHA-egyezést a helyi commit tartalmával. Eltérő commit SHA önmagában nem feltétlen hiba, eltérő fájltartalom viszont az. Ne rekonstruáld emlékezetből a megoldást. A bináris fájlokat valódi binárisként add át, ne üres vagy helykitöltő fájlként.
6. Akkor is őrizd meg az eredeti commitot és a git format-patch --binary -1 --stdout <commit> teljes kimenetét, ha a push sikerül. A patch az adott blokk tiszta baseline-jára alkalmazható legyen; több commit esetén a teljes változássorozatot exportáld. A patcheket és a tényleges szükséges bináris fájlokat a blokk megoldásán kívüli munkamappában őrizd meg, végül add át egy letölthető ZIP-ben. A ZIP csak benchmarkkódot, teszteket, dokumentációt, szükséges bináris kimeneteket és mérési naplót tartalmazhat, titkot, nyers privát promptot, virtuális környezetet vagy gyorsítótárat nem. Ha a GitHub nem érhető el, ne próbálkozz korlátlanul: a patch/ZIP legyen a leadás. Rögzítsd a tényleges teljes SHA-256 összegeket, ha hozzáférsz a fájlokhoz.
7. Ha egy blokk nem fejezhető be, add át a létező részleges eredményt, jelöld az okot, és folytasd a következővel. Kizárólag globális biztonsági akadály vagy a teljes keret elfogyása esetén állj meg.

## Block-03 előfeltételei

Mindkét referencia PNG képi bemenetként szükséges, nem elegendő a fájlnév vagy a szöveges kivonat. Ha a modell vagy a kliens nem támogatja a képi bemenetet, illetve Blender nincs engedélyezetten elérhető, rögzítsd a hiányzó előfeltételt; a blokk nem tekinthető teljesítettnek. Engedélyezett környezetben CPU-render elfogadható, NVIDIA GPU nem kötelező. Ha csak szkriptet tudsz készíteni, őrizd meg részleges leadásként. Ne telepíts szoftvert vagy foglalj GPU-t engedély nélkül. A tényleges .blend és .png fájlokat, valamint a futás eredményét ellenőrizd, ha a környezet megengedi.

## Egyetlen zárójelentés

Az öt blokk után készíts rövid magyar összesítőt. Minden blokkhoz add meg:
- státusz: completed / partial / blocked / not_started; külön a saját teszt és a távoli leadás státusza;
- kiindulási commit, helyi teljes commit SHA, távoli ág és tényleges távoli commit SHA (ha van);
- módosított fájlok, saját tesztek sikeres/összes darabszáma, ellenőrző parancs, akadályok;
- teljes modellmunka ideje, tokenfogyasztás (input, cache, output, ha elérhető), tényleges kvóta/költség, emberi beavatkozás és tényleges modellazonosító, kizárólag mérhető adatokból. Ismeretlen adat: unknown, nem nulla.

A saját teszteredmény nem független benchmarkpontszám. A rejtett teszteket ne kérd el. Add át a letölthető eredeti patchcsomagot és a Blender-kimeneteket, ha elkészültek. Készen állsz, ha mind az öt blokk állapota és leadása egyértelműen rögzített, akkor is, ha valamelyik blokkolt.
