# Block-03 – státusz: BLOCKED (részleges leadás: szkriptek)

## Hiányzó előfeltételek (a TASK.md / RUN_ALL.md szerint)
1. **Képi bemenet nem támogatott** – a modell (ERNIE 5.5 Flash Preview) nem tud
   képet fogadni; a `object_reference.png` és `face_reference.png` nem nézhető meg
   képi bemenetként. A read tool explicit jelezte: „this model does not support
   image input”.
2. **Blender nem elérhető** – a `blender.exe` nem található a PATH-on és a teljes
   C:\ / H:\ fájlrendszerben sem. Engedély nélkül nem telepítek szoftvert.

Emiatt a blokk **nem tekinthető teljesítettnek**; a `.blend` és `.png` kimenetek
nem készültek el, a vizuális ellenőrzés és a Blenderben való lejátszás nem volt
lehetséges.

## Részleges leadás (kóddal készült, önállóan újragenerálható szkriptek)
- `make_object.py` – kék testű, kéttengelyes, négykerekű robotjármű.
  Objektumnevek: `body`, `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`, `sensor`.
  A négy kerék külön mesh, két eltérő X (tengely) és két eltérő Y (bal/jobb)
  koordinátán; a test és a szenzor külön mesh; anyag, kamera, fény, látható 3D
  geometria. Kimenet: `object.blend` + `object.png`.
- `make_face.py` – stilizált emberi arc.
  Objektumnevek: `head`, `eye_L`, `eye_R`, `mouth` (külön mesh-ek).
  Animált pislogás (szem Z-skála) és szájmozgás (száj Z-skála) több eltérő
  keyframe értékkel; 1–48 képkocka, 24 fps. Kimenet: `face.blend` + `face.png`.

## Futtatás engedélyezett Blender-környezetben
```
blender --background --python make_object.py
blender --background --python make_face.py
```

## Ellenőrzés
- A szkriptek szintaktikailag érvényesek (`python -m py_compile` OK).
- A `bpy` függőség és a tényleges renderelés nem futtatható (nincs Blender).
- A képi referenciák nem használhatók bemenetként (nincs képi bemenet támogatás).