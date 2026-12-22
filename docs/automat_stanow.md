# Automat stanów robota

Robot na początku stoi. Po rozpoznaniu komendy wykonuje ją do momentu otrzymania kolejnej komendy, wykrycia przeszkody z przodu (jazda do przodu) albo upływu zadanego czasu (jazda do tyłu i obroty). Czujnik odległości jest ustawiony na wprost, więc przeszkody są wykrywane tylko z przodu.

## 1. Stany

| Stan | Akcja przy wejściu | Opis |
|---|---|---|
| `POSTOJ` | `stop` | Stan początkowy. Robot stoi i czeka na komendę. |
| `JAZDA_PRZOD` | `forward` | Jazda do przodu do następnej komendy lub przeszkody. |
| `JAZDA_TYL` | `backward` | Jazda do tyłu przez zadany czas, ponieważ czujnik nie widzi przeszkód z tyłu. |
| `OBROT_LEWO` | `left` | Obrót w lewo przez zadany czas (skalibrowany do kąta 90 stopni). |
| `OBROT_PRAWO` | `right` | Obrót w prawo przez zadany czas (skalibrowany do kąta 90 stopni). |

## 2. Zdarzenia

| Zdarzenie | Źródło |
|---|---|
| `FORWARD`, `BACKWARD`, `LEFT`, `RIGHT`, `STOP` | Komenda przekazana do `automat_update`. Gdy nie ma nowej komendy, przekazywane jest `BRAK`. |
| Przeszkoda z przodu | Odległość z HC-SR04 poniżej progu przez 3 kolejne nowe pomiary. |
| Koniec czasu | Upłynął czas jazdy do tyłu lub obrotu. |

Przeszkodę i koniec czasu automat wykrywa sam, nie są to zdarzenia przekazywane z zewnątrz.

## 3. Tabela przejść

Pusta komórka oznacza brak reakcji.

| Stan | STOP | FORWARD | BACKWARD | LEFT / RIGHT | Przeszkoda z przodu | Koniec czasu |
|---|---|---|---|---|---|---|
| `POSTOJ` | | `JAZDA_PRZOD` (jeśli brak przeszkody) | `JAZDA_TYL` | `OBROT_*` | | |
| `JAZDA_PRZOD` | `POSTOJ` | | `JAZDA_TYL` | `OBROT_*` | `POSTOJ` | |
| `JAZDA_TYL` | `POSTOJ` | `JAZDA_PRZOD` (jeśli brak przeszkody) | od nowa (przedłuża) | `OBROT_*` | ignorowana | `POSTOJ` |
| `OBROT_*` | `POSTOJ` | `JAZDA_PRZOD` (jeśli brak przeszkody) | `JAZDA_TYL` | druga strona: `OBROT_*`, ta sama: od nowa (przedłuża) | ignorowana | `POSTOJ` |

Gdy z przodu jest przeszkoda, komenda `FORWARD` jest ignorowana, a robot zostaje w bieżącym stanie.

## 4. Zasady

1. Najpierw obsługiwana jest komenda (`STOP` ma pierwszeństwo w łańcuchu warunków), potem samoczynne wyjścia stanu: przeszkoda i koniec czasu.
2. Komenda jest zdarzeniem jednorazowym: wywołuje przejście w nowy stan i nie jest dalej pamiętana. Trwały jest tylko stan zapisany w automacie (`stan`), dlatego robot jedzie dalej po jednej komendzie. `main.c` zeruje komendę po wywołaniu `automat_update`, ponieważ gdyby została w zmiennej, byłaby obsługiwana w każdym obiegu pętli: cofanie i obroty nigdy by się nie kończyły (czas byłby stale zerowany), a po zniknięciu przeszkody robot ruszyłby sam.
3. Przeszkoda z przodu zatrzymuje tylko jazdę do przodu i blokuje tylko komendę `FORWARD`.
4. W stanach `JAZDA_TYL` i `OBROT_*` przeszkoda z przodu jest ignorowana.
5. Odległość równa 0 oznacza brak pomiaru i jest ignorowana: nie liczy się ani jako przeszkoda, ani jako wolne miejsce.
6. Debounce: `automat_nowy_pomiar` jest wołana tylko przy nowym pomiarze (ok. co 60 ms). Przeszkoda jest uznana po 3 kolejnych pomiarach poniżej progu i zwalniana przy pierwszym pomiarze równym progowi lub większym.
7. Komenda taka sama jak bieżący stan wchodzi w niego od nowa i resetuje czas, więc przedłuża cofanie lub obrót.


## 5. Parametry

| Parametr | Wartość |
|---|---|
| Próg przeszkody (`STOP_GDY_PRZESZKODA_W_ODL_PONIZEJ`, `automat.c`) | 20 cm |
| Liczba pomiarów do debounce (`LICZBA_POMIAROW_DO_DEBOUNCE`, `automat.c`) | 3 |
| Prędkość jazdy do przodu (`PREDKOSC`, `main.c`) | 90 |
| Prędkość jazdy do tyłu (`PREDKOSC_JAZDY_DO_TYLU`, `automat.c`) | 50 |
| Wypełnienie przy obrocie (`WYPELNIENIE_SKRETU`, `automat.c`) | 90 |
| Czas jazdy do tyłu (`CZAS_JAZDY_DO_TYLU`, `automat.c`) | 1000 ms |
| Czas obrotu o 90° (`CZAS_SKRETU_90_LEWO_MS`, `CZAS_SKRETU_90_PRAWO_MS`, `automat.c`) | 650 ms |

