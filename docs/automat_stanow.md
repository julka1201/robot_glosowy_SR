# Automat stanów robota

Robot na początku stoi. Po rozpoznaniu komendy wykonuje ją do momentu otrzymania kolejnej komendy, wykrycia przeszkody z przodu (jazda do przodu) albo upływu zadanego czasu (jazda do tyłu i obroty). Przed skrętem robot staje, obraca czujnik serwem w stronę skrętu i skręca tylko wtedy, gdy jest tam wystarczająco dużo miejsca.

## 1. Stany

| Stan | Akcja przy wejściu | Opis |
|---|---|---|
| `POSTOJ` | `stop` (po skanie dodatkowo serwo na wprost) | Stan początkowy. Robot stoi i czeka na komendę. |
| `JAZDA_PRZOD` | `forward` | Jazda do przodu do następnej komendy lub przeszkody. |
| `JAZDA_TYL` | `backward` | Jazda do tyłu przez zadany czas, ponieważ czujnik nie widzi przeszkód z tyłu. |
| `SKAN_LEWO` | `stop`, serwo w lewo | Robot stoi. Po ustaleniu serwa następuje pomiar wolnego miejsca po lewej. |
| `SKAN_PRAWO` | `stop`, serwo w prawo | Jak wyżej, po prawej stronie. |
| `OBROT_LEWO` | serwo na wprost, `left` | Obrót w lewo przez zadany czas. |
| `OBROT_PRAWO` | serwo na wprost, `right` | Obrót w prawo przez zadany czas. |


## 2. Zdarzenia

| Zdarzenie | Źródło |
|---|---|
| `FORWARD`, `BACKWARD`, `LEFT`, `RIGHT`, `STOP` | Komenda z klasyfikatora. |
| Przeszkoda z przodu | Odległość z HC-SR04 poniżej progu przez 3 kolejne pomiary, przy czujniku ustawionym na wprost. |
| Koniec czasu | Upłynął czas jazdy do tyłu lub obrotu. |
| Koniec skanu | Serwo się ustaliło i wykonano 3 pomiary. Jest miejsce, gdy wszystkie są powyżej progu wolnego miejsca. |

## 3. Tabela przejść

Pusta komórka oznacza brak reakcji.

| Stan | STOP | FORWARD | BACKWARD | LEFT / RIGHT | Przeszkoda z przodu | Koniec czasu / skanu |
|---|---|---|---|---|---|---|
| `POSTOJ` | | `JAZDA_PRZOD` (jeśli brak przeszkody) | `JAZDA_TYL` | `SKAN_*` | | |
| `JAZDA_PRZOD` | `POSTOJ` | | `JAZDA_TYL` | `SKAN_*` | `POSTOJ` | |
| `JAZDA_TYL` | `POSTOJ` | `JAZDA_PRZOD` (jeśli brak przeszkody) | | `SKAN_*` | ignorowana | `POSTOJ` |
| `SKAN_*` | `POSTOJ` | ignorowana | ignorowana | ignorowana | ignorowana | jest miejsce: `OBROT_*`, brak miejsca: `POSTOJ` |
| `OBROT_*` | `POSTOJ` | `JAZDA_PRZOD` (jeśli brak przeszkody) | `JAZDA_TYL` | `SKAN_*` (przy tym samym kierunku ignorowana) | ignorowana | `POSTOJ` |

Gdy z przodu jest przeszkoda lub serwo nie jest jeszcze ustalone na wprost, komenda `FORWARD` jest ignorowana, a robot zostaje w bieżącym stanie.

## 4. Zasady

1. `STOP` ma najwyższy priorytet, potem przeszkoda, potem pozostałe komendy.
2. Komenda jest zdarzeniem: automat po jej odczytaniu zeruje ją. W przeciwnym razie po zniknięciu przeszkody robot ruszyłby sam.
3. Odczyt odległości jako przeszkody z przodu jest wiarygodny tylko wtedy, gdy czujnik jest ustawiony na wprost i serwo się ustaliło. Pomiary w trakcie ruchu serwa i przy czujniku skierowanym w bok nie służą do wykrywania przeszkód.
4. W stanach `JAZDA_TYL`, `SKAN_*` i `OBROT_*` przeszkoda z przodu jest ignorowana.
5. Odległość równa 0 lub poza zakresem czujnika oznacza brak pomiaru, a nie przeszkodę. Podczas skanu brak ważnego pomiaru oznacza odmowę skrętu (podejście zachowawcze).
6. Debounce: przeszkoda jest uznana po N kolejnych pomiarach poniżej progu. Opcjonalnie zwolnienie dopiero po przekroczeniu progu o zapas (histereza).
7. W stanie `SKAN_*` obsługiwana jest tylko komenda `STOP`. Stan jest krótki, a pozostałe komendy są ignorowane.
8. Czasy (jazda do tyłu, obroty, ustalenie serwa) mierzone są przez porównanie z `HAL_GetTick()` zapisanym przy wejściu w stan, bez `HAL_Delay()`.

## 6. Współpraca z modułem serwa

Automat korzysta z dwóch funkcji modułu serwa: ustawienia kierunku czujnika (wprost, lewo, prawo) oraz informacji, czy serwo się ustaliło. Serwo nie zwraca położenia, więc „ustalone” oznacza upływ czasu ustalenia od ostatniej komendy. Nazwy funkcji do uzgodnienia z autorem modułu serwa.

## 7. Parametry

| Parametr | Wartość | Uwagi |
|---|---|---|
| Próg przeszkody | 20 cm (obecnie w kodzie) | Do potwierdzenia testem z linijką i pomiarem drogi hamowania. |
| Liczba pomiarów N (debounce, skan) | 3 | |
| Próg wolnego miejsca do skrętu | Do ustalenia | Musi uwzględniać zasięg robota podczas obrotu w miejscu. |
| Kąt skanowania | Do kalibracji serwa | Kierunki lewo i prawo względem „na wprost”. |
| Czas ustalenia serwa | Do dobrania | Przed pomiarem po zmianie kąta. |
| Prędkość (`PREDKOSC`) | Obecnie 50 | Do ustalenia doświadczalnie. |
| Czas jazdy do tyłu | Do ustalenia | Dobrać doświadczalnie. |
| Czas obrotu o 90° | Do kalibracji | Dobrać doświadczalnie. |

## 8. Ograniczenia i dalsze kroki

- Pętla główna jest blokowana na ok. 100 ms (obliczanie MFCC i sieć), więc reakcja na koniec czasu, koniec skanu i przeszkodę może się opóźnić o tyle.
- Źródło komend: na razie scenariusz testowy (tablica par komenda-czas), docelowo wynik klasyfikatora z progiem pewności (softmax) i wymogiem tej samej klasy w 2 z 3 kolejnych okien.
- Obrót w miejscu przemiata tył robota, którego czujnik nie widzi. Skan sprawdza tylko stronę, w którą robot ma skręcić.