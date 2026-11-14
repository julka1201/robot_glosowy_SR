Skrypty w Pythonie: przygotowanie danych, MFCC, trening i kwantyzacja modelu, miksowanie szumu, zapis nagrań WAV z UART.


# Parametry MFCC

Wejście: nagranie 1 s, 16000 próbek int16 → dzielone przez 32768 (float32, zakres od −1 do 1).
Krótsze nagrania są dopełniane zerami na końcu do 16000 próbek.

| Parametr | Wartość | Nazwa w torchaudio |
| Częstotliwość próbkowania | 16 kHz | `sample_rate` |
| Długość ramki | 512 próbek (32 ms) | `n_fft`, `win_length` |
| Krok | 320 próbek (20 ms) | `hop_length` |
| Okno | Hann (okresowe) | domyślne |
| Dopełnianie na brzegach | brak, czyli 49 ramek dla 1 s | `center=False` |
| Widmo | kwadrat modułu FFT (energia) | `power=2.0` |
| Filtry mel | 40, trójkątne, skala HTK, bez normalizacji | `n_mels=40`, `mel_scale="htk"`, `norm=None` |
| Zakres częstotliwości | 20–4000 Hz | `f_min=20`, `f_max=4000` |
| Logarytm | ln(energia mel + 1e-6) | `log_mels=True` |
| DCT | typ II, normalizacja ortogonalna, pierwsze 13 współczynników | `n_mfcc=13` |
| Wyjście | macierz 49 × 13 (czas × współczynniki) | po transpozycji |

Etykiety klas (stała kolejność): 0 forward, 1 backward, 2 stop, 3 left, 4 right, 5 others, 6 silence

# Szkolenie i testowanie modelu

Aby przeszkolić i przetestować model należy znaleźć się w robot_glosowy_SR/ml/ i wywołać następujące polecenie:

python3 data_prep/dataset_split.py && python3 cnn/cnn_training.py && python3 cnn/cnn_test.py

Wersje bibliotek: torch 2.15.0, torchaudio 2.11.1.