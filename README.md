# broker-statement-anonymizer

Narzędzia do anonimizacji wyciągów z rachunków maklerskich. Usuwają dane osobowe (PII) z plików wyciągów, zachowując wszystkie dane finansowe potrzebne do rozliczenia podatkowego (PIT-38).

## Problem

Biura rachunkowe otrzymują od klientów wyciągi z zagranicznych brokerów w celu przygotowania zeznań PIT-38. Wyciągi te zawierają dane osobowe:

- imię i nazwisko właściciela rachunku
- numery kont maklerskich
- aliasy kont
- powiązania między kontami (transfery wewnętrzne)

Przed przekazaniem wyciągu do narzędzi obliczeniowych (np. [ePIT38](https://epit38.pl)) biuro może chcieć zanonimizować te dane — szczególnie gdy korzysta z narzędzi zewnętrznych lub chce przechowywać pliki bez danych osobowych.

## Obsługiwane brokerzy

| Broker | Format | Status |
|--------|--------|--------|
| Interactive Brokers | HTML (.htm) | Gotowy |
| Trading 212 | CSV | Planowany |
| Trading 212 CFD | CSV | Planowany |
| eToro | XLSX | Planowany |
| Plus500 CFD | CSV | Planowany |
| Degiro | CSV | Planowany |
| Saxo | CSV | Planowany |

## Wymagania

- Python 3.10+
- Brak zewnętrznych zależności (tylko biblioteka standardowa)

## Użycie

### Interactive Brokers

```bash
# Zapis do pliku
python brokers/interactive_brokers/anonymize.py wyciag.htm -o wyciag_anon.htm

# Wypisanie na stdout
python brokers/interactive_brokers/anonymize.py wyciag.htm > wyciag_anon.htm
```

### Co jest anonimizowane

| Pole | Przed | Po |
|------|-------|----|
| Imię i nazwisko | `Jan Kowalski` | `Anonim` |
| Numer konta | `U12345678` | `UANON0001` |
| Alias konta | `PP_GBP` | `ANON` |
| Powiązane konta | `U87654321`, `U77777777` | `UANON0002`, `UANON0003` |

Numery kont są zamieniane **deterministycznie** — ten sam numer konta zawsze otrzymuje ten sam alias w obrębie jednego pliku. Dzięki temu powiązania między kontami (np. transfery wewnętrzne) pozostają spójne.

### Co NIE jest zmieniane

Wszystkie dane potrzebne do rozliczenia podatkowego:

- symbole instrumentów (np. `AAPL`, `VWCE`)
- numery ISIN
- daty transakcji
- ilości (quantity)
- ceny (price, proceeds)
- prowizje (commissions)
- waluty
- dywidendy i odsetki
- wartości portfela (NAV, pozycje)

## Bezpieczeństwo

Skrypt działa **w pełni lokalnie** — żadne dane nie są wysyłane do sieci. Plik wejściowy jest czytany, przetwarzany w pamięci i zapisywany jako nowy plik. Oryginał nie jest modyfikowany.

## Struktura projektu

```
broker-statement-anonymizer/
├── README.md
└── brokers/
    ├── interactive_brokers/
    │   └── anonymize.py
    ├── trading212/
    ├── trading212_cfd/
    ├── etoro/
    ├── plus500_cfd/
    ├── degiro/
    └── saxo/
```

