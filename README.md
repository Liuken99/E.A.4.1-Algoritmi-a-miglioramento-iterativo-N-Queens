# N-Queens — Algoritmi di Ricerca Locale (Esercitazione 4 IA)

Implementazione in Python degli algoritmi di ricerca locale per il problema delle **N-Regine** (*N-Queens*), tradotta a partire dallo pseudocodice di riferimento in [`esercizio_n_queens_ia.txt`](esercizio_n_queens_ia.txt).

Il progetto utilizza esclusivamente la **libreria standard di Python** (nessuna dipendenza esterna) ed include visualizzazione della scacchiera, raccolta di statistiche dettagliate, script di benchmark comparativo e test unitari.

N.B. ad eccezione dello pseudocodice di riferimento, i file presenti nella repository sono stati generati tramite l'agente Antigravity (utilizzando Gemini 4 Neon).

---

## Formulazione del problema

- **Stato**: lista monodimensionale `S` di lunghezza `N`, in cui `S[c]` rappresenta l'indice di riga (`0 <= S[c] < N`) della regina posizionata nella colonna `c`. Questo garantisce per costruzione che vi sia sempre esattamente una regina per colonna.
- **Funzione euristica (`h`)**: numero di coppie di regine in conflitto (sulla stessa riga oppure sulla stessa diagonale).
- **Obiettivo**: trovare una configurazione tale che `h == 0`.
- **Vicino**: configurazione ottenuta spostando una singola regina in un'altra riga della stessa colonna.

---

## Struttura del repository

```text
.
├── README.md
├── .gitignore
├── esercizio_n_queens_ia.txt      # Pseudocodice originale di riferimento
├── main.py                        # CLI principale (esegue uno o tutti gli algoritmi con scacchiera e stats)
├── benchmark.py                   # Benchmark comparativo su più valori di N e più prove
├── nqueens/
│   ├── __init__.py
│   ├── common.py                  # Nodo, Statistiche, funzioni comuni, strategie vicino e stampa scacchiera
│   ├── steepest_descent.py        # Steepest Descent (+ variante con random restart)
│   ├── hill_climbing.py           # First-Choice Hill Climbing (+ variante con random restart)
│   └── simulated_annealing.py     # Cooling schedule geometrico e Simulated Annealing
└── tests/
    └── test_nqueens.py            # Suite di test unitari (unittest)
```

---

## Algoritmi implementati

1. **Steepest Descent** (`nqueens/steepest_descent.py`)
   - Valuta tutti i $N \cdot (N - 1)$ vicini possibili e sceglie il migliore (tie-breaking casuale).
   - Supporta mosse laterali fino a `max_laterali` consecutive per superare eventuali *spalle*.
   - Include la variante **`steepest_descent_con_restart`** con al massimo `max_restart` riavvii casuali.

2. **First-Choice Hill Climbing** (`nqueens/hill_climbing.py`)
   - Genera le mosse possibili in ordine casuale e seleziona il primo vicino strettamente migliorativo (o laterale, se entro `max_laterali`), evitando di valutare l'intero vicinato ad ogni passo.
   - Include la variante **`first_choice_hill_climbing_con_restart`**.

3. **Simulated Annealing** (`nqueens/simulated_annealing.py`)
   - Genera ad ogni passo un vicino casuale (`vicino_casuale`).
   - Accetta sempre mosse migliorative o laterali ($\Delta E \le 0$) e accetta mosse peggiorative ($\Delta E > 0$) con probabilità $p = e^{-\Delta E / T}$.

### Scelta della funzione `velocita_raffredd` (Cooling Schedule)

Nello pseudocodice teorico la funzione di raffreddamento è lasciata astratta come generica mappatura $t \mapsto T$. Per l'implementazione concreta in Python è stato adottato un raffreddamento geometrico ($T(t) = T_0 \cdot \alpha^t$, con arresto a $T < T_{\min}$), scelta standard in letteratura perché offre un buon compromesso tra velocità di convergenza e qualità dell'esplorazione: riduce rapidamente la temperatura nelle fasi iniziali e rallenta progressivamente in prossimità dello zero, concedendo più iterazioni per l'assestamento verso $h = 0$.

---

## Requisiti

- Python **3.10+** (nessun pacchetto esterno richiesto).

---

## Utilizzo

### 1. Esecuzione principale (`main.py`)

Esegue tutti gli algoritmi su una scacchiera $8 \times 8$ stampando stato, scacchiera, statistiche e tabella riepilogativa:

```bash
python3 main.py
```

Esempi con opzioni personalizzate:

```bash
# Scacchiera 12x12 con seed fisso per riproducibilità
python3 main.py -n 12 --seed 42

# Eseguire solo Simulated Annealing con parametri personalizzati
python3 main.py -n 8 -a simulated-annealing --t-iniziale 10.0 --alpha 0.999 --t-min 0.001

# Eseguire solo Steepest Descent con restart in formato ASCII
python3 main.py -n 8 -a steepest-restart --max-laterali 100 --max-restart 50 --ascii

# Senza stampa della scacchiera (utile per N grandi)
python3 main.py -n 20 --no-scacchiera
```

### 2. Esecuzione dei singoli moduli

Ogni algoritmo può essere eseguito anche direttamente come modulo Python:

```bash
python3 -m nqueens.steepest_descent -n 8 --restart
python3 -m nqueens.hill_climbing -n 8 --restart
python3 -m nqueens.simulated_annealing -n 8 --t-iniziale 10.0 --alpha 0.999 --t-min 0.001
```

### 3. Benchmark comparativo (`benchmark.py`)

Confronta tasso di successo, conflitti medi finali, passi medi, mosse laterali, restart, mosse peggiorative e tempo medio su più valori di $N$:

```bash
python3 benchmark.py --n 4 8 12 16 --prove 30 --seed 42
```

### 4. Test unitari

```bash
python3 -m unittest discover -s tests -v
```

---

## Esempio di output

```text
================================================================
Algoritmo : Steepest Descent
N         : 8
Esito     : SOLUZIONE TROVATA (h = 0)
Parametri : max_laterali=100
Stato S   : [5, 3, 6, 0, 7, 1, 4, 2]
Conflitti : h_iniziale = 10 -> h_finale = 0
Passi     : 8 (mosse laterali: 3)
Tempo     : 1.019 ms
================================================================
     0  1  2  3  4  5  6  7
   ┌────────────────────────┐
 0 │ ·  ·  ·  ♛  ·  ·  ·  · │
 1 │ ·  ·  ·  ·  ·  ♛  ·  · │
 2 │ ·  ·  ·  ·  ·  ·  ·  ♛ │
 3 │ ·  ♛  ·  ·  ·  ·  ·  · │
 4 │ ·  ·  ·  ·  ·  ·  ♛  · │
 5 │ ♛  ·  ·  ·  ·  ·  ·  · │
 6 │ ·  ·  ♛  ·  ·  ·  ·  · │
 7 │ ·  ·  ·  ·  ♛  ·  ·  · │
   └────────────────────────┘
```

---

## Risultati benchmark di esempio

Risultati ottenuti con `python3 benchmark.py --n 4 8 12 16 --prove 30 --seed 42` (`max_laterali=100`, `max_restart=50`, `T_0=10.0`, `alpha=0.999`, `T_min=0.001`):

### N = 8 (30 prove per algoritmo)

| Algoritmo | Successo (%) | h fin. medio | Passi medi | Mosse lat. medie | Restart medi | Peggiorative medie | Tempo medio (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Steepest Descent | 93.3% | 0.07 | 27.9 | 23.6 | - | - | 3.59 |
| Steepest Descent + Restart | 100.0% | 0.00 | 23.5 | 18.9 | 0.07 | - | 3.04 |
| First-Choice Hill Climbing | 86.7% | 0.13 | 56.8 | 50.7 | - | - | 2.32 |
| First-Choice Hill Climbing + Restart | 100.0% | 0.00 | 55.1 | 48.5 | 0.07 | - | 1.86 |
| Simulated Annealing | 100.0% | 0.00 | 2032.5 | 675.4 | - | 675.2 | 11.41 |

### N = 16 (30 prove per algoritmo)

| Algoritmo | Successo (%) | h fin. medio | Passi medi | Mosse lat. medie | Restart medi | Peggiorative medie | Tempo medio (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Steepest Descent | 90.0% | 0.10 | 33.4 | 25.0 | - | - | 63.73 |
| Steepest Descent + Restart | 100.0% | 0.00 | 33.0 | 23.9 | 0.03 | - | 62.67 |
| First-Choice Hill Climbing | 80.0% | 0.20 | 101.8 | 88.8 | - | - | 22.54 |
| First-Choice Hill Climbing + Restart | 100.0% | 0.00 | 108.3 | 94.0 | 0.10 | - | 23.61 |
| Simulated Annealing | 90.0% | 0.10 | 2181.8 | 769.4 | - | 699.7 | 58.47 |
