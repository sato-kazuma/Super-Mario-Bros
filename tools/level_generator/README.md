# Level Generator Tool

Converte le GIF NES dei livelli in tile_rows[] per level_data.py.

## Uso rapido

```
cd tools/level_generator
python main.py ../../assets/levels/mario-1-1.gif
python main.py ../../assets/levels/mario-1-1.gif 0 50   # solo colonne 0-49
python main.py ../../assets/levels/mario-2-1.gif --all  # tutti i livelli della GIF
```

## Output

Stampa il codice Python con tile_rows[] pronto per il copia-incolla in level_data.py.

## Files

- main.py         → entrypoint CLI
- encoder.py      → classe LevelEncoder (logica di conversione pixel→tile)
- palette.py      → palette NES per ogni tipo di livello
- output.py       → formattazione dell'output Python
