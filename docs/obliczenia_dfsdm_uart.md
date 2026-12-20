# Obliczenia parametrów łańcucha audio: DFSDM, DMA, USART i timery

Obliczenia, z których wynikają ustawienia w STM32CubeMX dla ścieżki: mikrofon → DFSDM → DMA → USART2 oraz dla timerów TIM1 (PWM silników), TIM2 (pomiar echa) i TIM4 (PWM serwa).

## 1. Dane wejściowe

| Wielkość | Wartość | Pochodzenie |
|---|---|---|
| Częstotliwość taktowania rdzenia i DFSDM, $f_{DFSDM}$ | 80 MHz | założenia projektu; konfiguracja zegarów w CubeMX |
| Docelowa częstotliwość próbkowania, $f_s$ | 16 kHz | założenia projektu; zgodne z danymi uczącymi (Google Speech Commands: WAV 16 kHz, 16-bit) |
| Zakres zegara mikrofonu MP34DT01 | 1 – 3,25 MHz | nota mikrofonu MP34DT01 |
| Dzielnik zegara wyjściowego DFSDM, CKOUTDIV | 2 – 256 | RM0351 |
| Współczynnik oversamplingu filtra, FOSR | 1 – 1024 (Sinc1–3, FastSinc); 1 – 215 (Sinc4); 1 – 73 (Sinc5) | RM0351 |
| Współczynnik oversamplingu integratora, IOSR | 1 – 256 | RM0351 |
| Rząd filtra Sinc | 1 – 5 (lub FastSinc) | RM0351 |
| Szerokość wyniku filtra | 24 bity ze znakiem | RM0351 |
| Format 1 próbki w pamięci | 16 bitów (2 B) | założenia projektu; zgodne z danymi uczącymi (Google Speech Commands: WAV 16 kHz, 16-bit) |
| Pamięć SRAM | 128 KiB | założenia projektu; DS10198 |
| Okno odświeżania | 250 ms (4000 próbek) | założenia projektu: okno analizy 1 s przesuwane co 250 ms |
| Okres sygnału sterującego serwa | 20 ms (50 Hz) | nota serwa SG90 |
| Szerokość impulsu sterującego serwa | 1–2 ms, przy czym 1,5 ms odpowiada położeniu środkowemu | nota serwa SG90 |

## 2. Zegar mikrofonu (CKOUT)

Zegar mikrofonu powstaje przez podzielenie zegara systemowego:

$$f_{CKOUT} = \frac{f_{DFSDM}}{\mathrm{CKOUTDIV}}$$

### 2.1. Ograniczenie z noty mikrofonu

$$1\ \mathrm{MHz} \le \frac{80\ \mathrm{MHz}}{\mathrm{CKOUTDIV}} \le 3{,}25\ \mathrm{MHz}$$

$$\frac{80}{3{,}25} = 24{,}6 \le \mathrm{CKOUTDIV} \le \frac{80}{1} = 80
\quad\Rightarrow\quad 25 \le \mathrm{CKOUTDIV} \le 80$$

### 2.2. Ograniczenie z wymaganej częstotliwości próbkowania

Współczynnik decymacji całej ścieżki wynosi

$$D = \frac{f_{CKOUT}}{f_s} = \frac{80\ \mathrm{MHz}}{\mathrm{CKOUTDIV}\cdot 16\ \mathrm{kHz}} = \frac{5000}{\mathrm{CKOUTDIV}}$$

Filtr sprzętowy realizuje tylko decymację całkowitą (FOSR i IOSR są liczbami całkowitymi, a $D$ jest ich iloczynem), więc aby uzyskać dokładnie 16 kHz, $D$ musi być liczbą całkowitą, czyli CKOUTDIV musi dzielić 5000. W przedziale 25 – 80 spełniają to trzy wartości:

| CKOUTDIV | $f_{CKOUT}$ | $D = f_{CKOUT}/16\ \mathrm{kHz}$ |
|---|---|---|
| 25 | 3,2 MHz | 200 |
| **40** | **2 MHz** | **125** |
| 50 | 1,6 MHz | 100 |

Pozostałe wartości z przedziału dają $D$ niecałkowite i dokładnie 16 kHz nie da się wtedy uzyskać.

Przyjęto **CKOUTDIV = 40**, czyli $f_{CKOUT} = 2$ MHz i $D = 125$. Uzasadnienie: wartość leży w środku dozwolonego zakresu (zapas po obu
stronach, w odróżnieniu od 3,2 MHz tuż pod górną granicą) i daje większe nadpróbkowanie niż
1,6 MHz.

## 3. Filtr cyfrowy: decymacja

Częstotliwość próbkowania na wyjściu filtra dla trybu Fast Mode i Continuous (RM0351), przy czym u nas $f_{CKIN} = f_{CKOUT}$ (zegar wewnętrzny):

$$f_s = \frac{f_{CKOUT}}{\mathrm{FOSR}\cdot\mathrm{IOSR}}$$

$$\mathrm{FOSR}\cdot\mathrm{IOSR} = D = 125$$

Przyjęto $\mathrm{IOSR} = 1$ (integrator nie wprowadza dodatkowej decymacji), stąd
$\mathrm{FOSR} = 125$.

Sprawdzenie: $f_s = 2\,000\,000 / (125\cdot 1) = 16\,000$ Hz.

Przy wyłączonym Fast Mode jedna konwersja trwałaby $\mathrm{FOSR}\cdot(\mathrm{IOSR}-1+4)+(4+1) = 505$ taktów (RM0351), co dałoby ok. 3,96 kHz zamiast 16 kHz. Dlatego Fast Mode i Continuous Mode muszą być włączone.

## 4. Filtr cyfrowy: rząd filtra Sinc

Charakterystyka amplitudowa filtra Sinc rzędu $N$ przy decymacji $D$ (wyprowadzona z transmitancji filtra Sinc podanej w RM0351):

$$\bigl|H(f)\bigr| = \left|\frac{\sin\!\bigl(\pi f D / f_{CKOUT}\bigr)}{D\,\sin\!\bigl(\pi f / f_{CKOUT}\bigr)}\right|^{N}$$

Zera filtra leżą w wielokrotnościach $f_s = 16$ kHz. Obliczone wartości dla
$f_{CKOUT} = 2$ MHz i $D = 125$:

| Częstotliwość | Sinc3 | Sinc4 |
|---|---|---|
| 1 kHz | −0,17 dB | −0,22 dB |
| 4 kHz | −2,74 dB | −3,65 dB |
| 8 kHz ($f_s/2$) | −11,77 dB | −15,69 dB |

Aliasing: sieć korzysta z pasma 0 – 4 kHz (którego używa u nas MFCC). Po decymacji do 16 kHz do tego pasma zawijają się składowe leżące w odległości do 4 kHz od wielokrotności 16 kHz. Najsłabiej tłumione jest najbliższe pasmo, czyli 12 – 20 kHz (16 kHz ± 4 kHz), w którym tłumienie wynosi co najmniej (ze wzoru na charakterystykę filtra Sinc dla $f_{CKOUT}$ = 2 MHz i FOSR = 125):

| Filtr | Tłumienie w paśmie 12 – 20 kHz |
|---|---|
| Sinc3 | ≥ 31,4 dB |
| Sinc4 | ≥ 41,8 dB |

Przyjęto **Sinc4**: lepsze tłumienie składowych aliasujących (o ok. 10 dB) kosztem
dodatkowego spadku ok. 0,9 dB przy 4 kHz.

Rząd 5 odpada, bo dla $\mathrm{FOSR}=125$ maksymalna wartość wyniku, $125^5 = 30\,517\,578\,125$, przekraczałaby $2^{31} = 2\,147\,483\,648$, czyli zakres 32-bitowej liczby ze znakiem (RM0351: „Result can overflow on full scale input (> 32-bit signed integer)”). RM0351 dopuszcza dla Sinc5 tylko $\mathrm{FOSR}\le 73$.

## 5. Szerokość słowa i przesunięcie bitowe

### 5.1. Maksymalna wartość wyniku filtra

Wartość szczytowa wyniku zależy od rzędu filtra oraz od FOSR i IOSR. Z tabel RM0351 (wiersze „x”, gdzie $x$ oznacza FOSR w tab. 163, a IOSR w tab. 164) wynika, że dla filtra Sinc rzędu $N$ wartość szczytowa po filtrze wynosi $\mathrm{FOSR}^{N}$.

Czynnik IOSR mnoży się przez wynik filtra, co wynika z wiersza „x” w tab. 164, w którym IOSR występuje jako czynnik przy $\mathrm{FOSR}^{N}$ (kropka w tej tabeli oznacza mnożenie, o czym świadczą podane w niej wartości liczbowe). Stąd wzór (zapis własny, wynikający z tabel 163 i 164):

$$P = \mathrm{FOSR}^{\,N}\cdot \mathrm{IOSR}.$$

Dla wybranego filtra Sinc4 ($N = 4$), FOSR = 125 i IOSR = 1:

$$P = 125^{4}\cdot 1 = 244\,140\,625 \approx 2^{27{,}9}.$$

Zgodnie z RM0351 dla filtrów Sinc rzędu $N$ musi być spełniony warunek:

$$\mathrm{FOSR}^{N}\cdot \mathrm{IOSR} \le 2^{31}.$$

Wynika on z tego, że wynik musi się mieścić w 32-bitowym rejestrze ze znakiem. Dla Sinc4, FOSR = 125 i IOSR = 1:

$$125^{4}\cdot 1 = 244\,140\,625 < 2^{31} = 2\,147\,483\,648,$$

czyli warunek jest spełniony.

### 5.2. Przesunięcie do 24 bitów (Right Bit Shift)

Wynik filtra jest zapisywany jako liczba 24-bitowa ze znakiem, więc jej największa wartość nie może przekraczać $2^{23}-1 = 8\,388\,607$.

Liczba bitów potrzebna na wartość szczytową ze znakiem:

$$\lceil \log_2 P \rceil + 1 = 28 + 1 = 29\ \text{bitów}$$

Wynik ma mieścić się w 24 bitach, więc potrzebne jest przesunięcie o $29 - 24 = 5$ bitów w prawo. Sprawdzenie warunku:

$$\frac{244\,140\,625}{2^{5}} \approx 7\,629\,394 < 2^{23}-1 = 8\,388\,607$$

Warunek jest spełniony (✔).

**Right Bit Shift = 5.**

### 5.3. Zapis 16 bitów

Wynik 24-bitowy jest zapisany w rejestrze danych filtra w bitach 31:8 (RM0351, rejestr DFSDM_FLTxRDATAR). Odczyt starszej połówki rejestru (bity 31:16) daje więc 16 najstarszych bitów wyniku, czyli wynik podzielony przez $2^8$. Starsze bity niosą wielkość i znak próbki, więc są najważniejsze. Łączne przesunięcie względem wartości surowej wynosi więc $5 + 8 = 13$ bitów.

Próbka zapisana w buforze ma 16 bitów ze znakiem, więc jej największa wartość nie może przekraczać $2^{15}-1 = 32\,767$. Sprawdzenie dla wartości szczytowej po przesunięciu o 13 bitów:

$$\frac{244\,140\,625}{2^{13}} \approx 29\,802 < 2^{15}-1 = 32\,767$$

Warunek jest spełniony (✔).

## 6. Pamięć i przepływ danych

| Wielkość | Obliczenie | Wynik |
|---|---|---|
| Bufor 1 s | $16\,000 \cdot 2\ \mathrm{B}$ | 32 000 B |
| Udział w SRAM | $32\,000 / 131\,072$ | 24,4 % |
| Okno odświeżania 250 ms | $0{,}25\ \mathrm{s}\cdot 16\,000$ | 4000 próbek (2 B na próbkę, czyli 8000 B) |
| Przerwanie połowy bufora DMA o długości $L$ próbek | $T = (L/2)/f_s$ | dla $L=16\,000$: 500 ms; dla $L=8000$: 250 ms |

Przerwania DMA (połowy i końca transferu) występują co $L/2$ próbek. Aby uzyskać odświeżanie co 250 ms, bufor DMA musi mieć 8000 próbek. 

## 7. USART2

### 7.1. Wymagana przepustowość

Strumień danych: $16\,000\ \mathrm{próbek/s} \cdot 2\ \mathrm{B} = 32\,000\ \mathrm{B/s}$.
Format ramki 8N1: 1 bit startu + 8 bitów danych + 1 bit stopu = 10 bitów na bajt.

$$v_{wym} = 32\,000 \cdot 10 = 320\,000\ \mathrm{bit/s}$$

### 7.2. Wybór prędkości

| Prędkość | Przepustowość użytkowa | Ocena |
|---|---|---|
| 230 400 Bd | 23 040 B/s | za mała |
| **460 800 Bd** | **46 080 B/s** | **wystarczająca, zapas 44 %** |
| 921 600 Bd | 92 160 B/s | większy zapas, niepotrzebny |

### 7.3. Dzielnik prędkości

Zegar USART2 pochodzi z PCLK1 = 80 MHz (konfiguracja zegarów w CubeMX, źródło zegara USART2: PCLK1). Dla oversamplingu 16 (ustawienie domyślne):

$$\mathrm{USARTDIV} = \frac{f_{PCLK}}{\mathrm{baud}} = \frac{80\ \mathrm{MHz}}{460\,800} = 173{,}61 \;\Rightarrow\; \mathrm{BRR} = 174$$

Rzeczywista prędkość i błąd:

$$\mathrm{baud}_{rz} = \frac{80\,000\,000}{174} = 459\,770\ \mathrm{Bd}, \qquad
\delta = \frac{459\,770 - 460\,800}{460\,800}\cdot 100\,\% = -0{,}22\,\%$$

Błąd rzędu 0,2 % jest pomijalny.

## 8. Timery

### 8.1. TIM1: PWM silników (ENA, ENB)

Docelowa częstotliwość PWM wynosi 16 kHz. Wybraliśmy taką wartość, ponieważ pozwala to ograniczyć słyszalne piski uzwojeń silnika i zmniejszyć pulsacje prądu. Wartość 16 kHz leży na górnej granicy pasma słyszalnego. Dodatkowo, gdyby zakłócenie od PWM przedostało się do toru mikrofonu, to po decymacji do 16 kHz trafiłoby na 0 Hz, MFCC tego nie używa (liczy od 20 Hz, czyli powyżej składowej stałej), a filtr Sinc ma w 16 kHz zero.

TIM1 leży na magistrali APB2 (DS10198) i jest taktowany z zegara systemowego 80 MHz (konfiguracja zegarów w CubeMX; preskalery AHB i APB2 = 1), więc z zależności

$$f_{PWM} = \frac{f_{TIM1}}{(\mathrm{PSC}+1)\,(\mathrm{ARR}+1)}$$

wynika, że iloczyn musi wynosić

$$(\mathrm{PSC}+1)\,(\mathrm{ARR}+1) = \frac{80\ \mathrm{MHz}}{16\ \mathrm{kHz}} = 5000.$$

Przyjęto $\mathrm{PSC}=0$ (rejestr TIM1) i $\mathrm{ARR}=4999$. Sprawdzenie:

$$f_{PWM} = \frac{80\ \mathrm{MHz}}{(0+1)(4999+1)} = 16\ \mathrm{kHz}.$$

### 8.2. TIM2: pomiar czasu echa (Echo, PB3)

TIM2 leży na magistrali APB1 (DS10198) i jest taktowany z zegara systemowego 80 MHz (konfiguracja zegarów w CubeMX; preskalery AHB i APB1 = 1).

Chcieliśmy, aby jeden tick licznika trwał 1 µs, bo odczyt licznika jest wtedy od razu czasem w mikrosekundach. Z zależności

$$f_{tick} = \frac{80\ \mathrm{MHz}}{\mathrm{PSC}+1} = 1\ \mathrm{MHz}$$

wynika $\mathrm{PSC}+1 = 80$, czyli przyjęto $\mathrm{PSC}=79$.

Maksymalny zasięg czujnika HC-SR04 wynosi 4 m (nota czujnika). Odpowiada mu najdłuższy czas echa (prędkość dźwięku $c \approx 343$ m/s, droga tam i z powrotem):

$$t_{max} = \frac{2\cdot 4\ \mathrm{m}}{343\ \mathrm{m/s}} = 23{,}3\ \mathrm{ms}.$$

Przy 1 µs na tick odpowiada to 23 324 tickom. Aby licznik nie zawinął się więcej niż raz w trakcie pomiaru, okres licznika musi być dłuższy od $t_{max}$, czyli $\mathrm{ARR}+1 \ge 23\,324$. Przyjęto $\mathrm{ARR}=65\,535$ (maksimum zakresu 16-bitowego), co daje okres przepełnienia $65\,536\cdot 1\ \mu\mathrm{s} = 65{,}5\ \mathrm{ms}$. 
Impuls echa jest krótszy niż okres licznika, więc między zboczami licznik zawija się co najwyżej raz.

Przeliczenie czasu na odległość:

$$d = \frac{c\cdot t}{2}$$
Prędkość dźwięku w powietrzu przeliczona na cm/µs:

$$c = 343{,}2\ \frac{\mathrm{m}}{\mathrm{s}} = 34\,320\ \frac{\mathrm{cm}}{\mathrm{s}} = 34\,320\cdot 10^{-6}\ \frac{\mathrm{cm}}{\mu\mathrm{s}} = 0{,}03432\ \frac{\mathrm{cm}}{\mu\mathrm{s}}$$

Po podstawieniu (dzielenie przez 2 uwzględnia drogę do przeszkody i z powrotem):

$$d[\mathrm{cm}] = \frac{0{,}03432}{2}\cdot t[\mu\mathrm{s}] = 0{,}01716\cdot t[\mu\mathrm{s}]$$
Rozdzielczość pomiaru: 1 µs odpowiada $0{,}5\cdot 343\cdot 10^{-6}\ \mathrm{m} \approx 0{,}17$ mm.

### 8.3. TIM4: PWM serwa (SERWO, PB6)

Serwo, na którym obraca się czujnik HC-SR04, jest sterowane sygnałem prostokątnym o stałym okresie 20 ms (50 Hz), w którym szerokość impulsu zadaje kąt wychylenia: ok. 1 ms odpowiada jednemu skrajnemu położeniu, 1,5 ms położeniu środkowemu, a ok. 2 ms drugiemu skrajnemu. Czasy te (okres 20 ms oraz szerokości impulsu 1 ms, 1,5 ms i 2 ms) pochodzą z noty serwa SG90. 

Sygnał generuje kanał 1 timera TIM4 (pin PB6, TIM4_CH1).
TIM4 leży na magistrali APB1 (DS10198) i jest taktowany z zegara systemowego 80 MHz (konfiguracja zegarów w CubeMX; preskalery AHB i APB1 = 1). Podobnie jak w TIM2 przyjęto krok licznika 1 µs, dzięki czemu wartość rejestru CCR jest od razu szerokością impulsu w mikrosekundach:

$$f_{tick} = \frac{80\ \mathrm{MHz}}{\mathrm{PSC}+1} = 1\ \mathrm{MHz} \;\Rightarrow\; \mathrm{PSC}+1 = 80,\ \mathrm{PSC}=79.$$

Okres 20 ms przy kroku 1 µs to 20 000 kroków, a licznik liczy od 0 do ARR, więc

$$\mathrm{ARR}+1 = \frac{20\ \mathrm{ms}}{1\ \mu\mathrm{s}} = 20\,000 \;\Rightarrow\; \mathrm{ARR}=19\,999.$$

Wartość mieści się w zakresie 16-bitowego licznika TIM4 ($\le 65\,535$). Sprawdzenie:

$$f_{PWM} = \frac{80\ \mathrm{MHz}}{(79+1)(19999+1)} = 50\ \mathrm{Hz}.$$

W trybie PWM 1 wyjście jest w stanie wysokim, dopóki licznik jest mniejszy od CCR, czyli przez CCR kroków, stąd szerokość impulsu

$$t_{imp} = \mathrm{CCR}\cdot 1\ \mu\mathrm{s}.$$

Zakres sterowania 1–2 ms z noty serwa odpowiada więc CCR = 1000–2000, a położenie środkowe (1,5 ms) CCR = 1500. Wypełnienie dla położenia środkowego wynosi $1500/20\,000 = 7{,}5\,\%$.

## 9. Zestawienie ustawień CubeMX wynikających z obliczeń

| Ustawienie | Wartość |
|---|---|
| DFSDM: źródło zegara wyjściowego | zegar systemowy |
| DFSDM: dzielnik wyjściowy (CKOUTDIV) | 40 (2 MHz) |
| Filtr: rząd | Sinc4 |
| Filtr: FOSR | 125 |
| Filtr: IOSR | 1 |
| Filtr: Continuous Mode | włączony |
| Filtr: Fast Mode | włączony |
| Kanał: Right Bit Shift | 5 |
| Częstotliwość wyjściowa | 16 kHz |
| Zapis do pamięci | 16 bitów (starsza połówka rejestru) |
| USART2: prędkość, format | 460 800 Bd, 8N1 |
| TIM1: PSC / ARR | 0 / 4999 |
| TIM2: PSC / ARR | 79 / 65535 |
| TIM4: PSC / ARR | 79 / 19999 |
| TIM4 (kanał 1, serwo): tryb | PWM Generation CH1, PWM mode 1, polaryzacja High |
| TIM4 (kanał 1, serwo): CCR | 1000–2000 (1500 = położenie środkowe; wartości z noty serwa, do potwierdzenia doświadczalnie) |