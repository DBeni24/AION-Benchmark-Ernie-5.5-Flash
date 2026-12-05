# Block-02 – szolgáltatóválasztó (router)

## `route(task, providers)`

A `task` kulcsai: `private`, `vision`, `max_cost`, `min_quality`.
A `providers` elemek: `name`, `local`, `vision`, `enabled`, `cost`, `quality`, `free_left`.

### Kizárási szabályok
- `enabled == False` → kizárva.
- `private` feladatnál a nem `local` szolgáltató kizárva.
- `vision` feladatnál a látás nélküli (`vision == False`) kizárva.
- `cost > max_cost` → kizárva.
- `quality < min_quality` → kizárva.
- Ingyenes (`cost == 0`), nem helyi szolgáltató `free_left <= 0` esetén kizárva.

### Választás
A maradék közül a **legkisebb `cost`**, majd a **nagyobb `quality`**, majd a **név szerint növekvő** sorrend nyer. Visszatérés: név vagy `None`.

### Garanciák
- Nincs hálózati hívás.
- Nincs automatikus fizetős fallback.
- A bemenet nem módosul.

## Ellenőrzés
```
python -m unittest test_block02 -v
```
A tesztek determinisztikusak és hálózatmentesek.