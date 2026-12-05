# Block-04 – változásleírás

## Mit tartalmaz
- `ledger/report.py`: `summarize(rows, month, vat=0.27)` implementálva.
  - Csak a `YYYY-MM` hónap és a `success`/`failed` státusz számít; a `cancelled` nem.
  - Azonos `id` esetén az első előfordulás számít.
  - `net_huf` decimálissá alakítható és nem negatív; hibás adat/dátum/hiányzó kulcs/negatív összeg → `ValueError`.
  - Bruttó összeg szolgáltatónként, `Decimal` `ROUND_HALF_UP`, 2 tizedes.
  - Üres lista → üres `dict`. A `vat` nem negatív.
- `ledger/export.py`: `to_csv(summary)` implementálva.
  - Fejléc: `provider,gross_huf`; szolgáltatónév szerint növekvő rendezés; 2 tizedes; szabványos CSV idézőjelezés; LF sorvég.
- `test_block04.py`: saját unittest tesztek (determinisztikus, hálózatmentes).
- A `ledger/__init__.py` public API változatlan.

## Ellenőrzés
```
python -m unittest test_block04 -v
```

## Megoldási döntések
- A `summarize` visszatérési értéke `Decimal` (2 tizedesre kerekítve), mert a feladat kifejezetten `Decimal ROUND_HALF_UP`-ot ír elő.
- Minden sor (a duplikátumokat és a más hónapból származókat is) validálásra kerül, így a hibás adat minden esetben `ValueError`-t okoz.
- A `to_csv` `Decimal`-ot és `float`-ot is elfogad, mindig 2 tizedesre kerekítve.