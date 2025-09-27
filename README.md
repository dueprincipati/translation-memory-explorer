# Translation Memory Explorer

Un'applicazione web per esplorare e analizzare memorie di traduzione TMX.

## Struttura del Progetto

```
traduzione/
├── app.py                      # Applicazione Flask principale
├── src/
│   ├── tmx_parser.py          # Parser per file TMX
│   ├── stats.py               # Calcolo statistiche
│   └── utils.py               # Utilità varie
├── templates/
│   ├── base.html              # Template base
│   ├── index.html             # Homepage
│   └── explorer.html          # Interfaccia explorer
├── static/
│   ├── css/
│   │   └── style.css          # Stili CSS
│   └── js/
│       └── app.js             # JavaScript frontend
├── data/
│   ├── mvp_subset.json        # Dataset MVP
│   └── mvp_subset.tmx         # Dataset MVP (formato TMX)
└── requirements.txt           # Dipendenze Python
```

## Setup

1. Creare ambiente virtuale:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
```

2. Installare dipendenze:
```bash
pip install -r requirements.txt
```

3. Avviare l'applicazione:
```bash
python app.py
```

## Features MVP

- [x] Parser TMX basilare
- [x] Visualizzazione segmenti con paginazione
- [x] Ricerca testuale semplice
- [x] Statistiche base (conteggi, lunghezze)
- [ ] Export in vari formati
- [ ] Filtri avanzati

## Roadmap

### Fase 1: MVP Base ✨
- Interfaccia web minimale
- Browse e search dei segmenti
- Statistiche essenziali

### Fase 2: Funzionalità Smart
- Ricerca semantica
- Similarity finder
- Quality metrics

### Fase 3: Multi-Dataset
- Upload multipli TMX
- Cross-corpus comparison
- Merge intelligente