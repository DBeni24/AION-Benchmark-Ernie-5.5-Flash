# Block-01 – változásleírás (hibajavítás)

## A scheduler.py hibái és javításai
1. **Állapotszűrés hiányzott** – csak `queued` állapotú feladat választható; a nem queued sorok kimaradnak.
2. **Költségfeltétel** – csak nem negatív egész költségű feladat választható (`bool` és nem-`int` kizárva).
3. **Kerethatár** – `cost < remaining` helyett `cost <= remaining` (a keretbe éppen beleférő is választható).
4. **Prioritás iránya** – `min` helyett `max` (nagyobb priority nyer).
5. **Egyenlőség** – a `max` az első maximális elemet adja vissza, így a bemeneti sorrend marad.
6. A bemenet nem módosul (nincs helyben végzett rendezés/módosítás).

## API
A `pick(jobs, available, remaining)` aláírás változatlan; visszatérés `id` vagy `None`.

## Ellenőrzés
```
python -m unittest test_block01 -v
```