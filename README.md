# Robot sterowany głosem

Dwukołowy robot mobilny sterowany komendami głosowymi. Rozpoznawanie mowy działa w całości na mikrokontrolerze STM32 – bez komputera i bez połączenia z internetem – a sam robot jest zasilany z własnych baterii.

## Zasada działania

1. Mikrofon na płytce STM32L476G-DISCO rejestruje dźwięk (interfejs DFSDM, przesyłanie danych przez DMA).
2. Z nagrania obliczane są cechy MFCC (współczynniki mel-cepstralne).
3. Mała sieć konwolucyjna (CNN) uruchamiana na mikrokontrolerze (X-CUBE-AI), klasyfikuje wypowiedziane słowo.
4. Rozpoznana komenda steruje silnikami za pośrednictwem sterownika L298N.

Z przodu robota znajduje się czujnik odległości HC-SR04.

## Rozpoznawane komendy

`forward`, `backward`, `left`, `right`, `stop` oraz dwie klasy pomocnicze: „inne słowa” i „cisza”.

Nagrania pochodzą ze zbioru Speech Commands (P. Warden, [*Speech Commands: A Dataset for Limited-Vocabulary Speech Recognition*](https://arxiv.org/abs/1804.03209), 2018, licencja CC BY 4.0). Komendy są w nim nagrane po angielsku.

## Wykorzystany sprzęt

- płytka STM32L476G-DISCO
- sterownik silników L298N i dwa silniki szczotkowe prądu stałego z kołami
- czujnik odległości HC-SR04
- zasilanie bateryjne

## Wykorzystane technologie

C (STM32 HAL, STM32CubeIDE), Python (PyTorch), X-CUBE-AI.

## Struktura repozytorium

- `ml/` – część uczenia maszynowego (Python)
  - `data_prep/` – przygotowanie danych: podział na zbiory treningowy, walidacyjny i testowy (klasy „inne słowa” i „cisza”), dodawanie szumu, generowanie tablic MFCC dla mikrokontrolera, zapis nagrań z UART do plików WAV
  - `cnn/` – model sieci CNN oraz skrypty trenowania i testowania (PyTorch)
- `firmware/` – projekt STM32CubeIDE (`VoiceBot`): sterowanie napędem, czujnik odległości HC-SR04, MFCC w C, uruchomienie sieci (X-CUBE-AI) i automat stanów
- `docs/` – dokumentacja: mapa wyprowadzeń (`piny.md`), obliczenia konfiguracji DFSDM i UART (`obliczenia_dfsdm_uart.md`)
