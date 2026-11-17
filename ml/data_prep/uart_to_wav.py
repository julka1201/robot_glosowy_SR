#Format strumienia:
# -16 bitów ze znakiem, 
# -od najmłodszego bajtu (little-endian), 
# -jeden kanał, 
# -16 kHz, 
# -460 800 Bd, 
# -płytka zaczyna wysyłać po resecie
import wave
import numpy as np

#testowa sinusoida
czas_trwania = 2.0
probkowanie = 16000
czestotliwosc = 1000
t = np.linspace(0, czas_trwania, int(probkowanie * czas_trwania), endpoint=False)
fala = np.sin(2 * np.pi * czestotliwosc * t)
# Dźwięk 16-bitowy to wartości z zakresu od -32768 do 32767 czyli mnozenie fali przez max wartosc, żeby osiagała każdą z tego przedziału
fala_16bit = (fala * 32767).astype('<i2') #i- l.całkowita ze znakiem , 2-l.bajtów na jedną liczbę (16 bitów), < - little-endian
surowe_bajty = fala_16bit.tobytes()
#zapis surowych bajtów do pliku .wav
with wave.open("ml/data_prep/nagranie_z_testowego_sinusa.wav", "wb") as file_wav:
    file_wav.setnchannels(1) #liczba kanałów (mono)
    file_wav.setsampwidth(2) #(rozmiar próbki w bajtach; od −32 768 do +32 767 czyli 65 536=2 bajty) 
    file_wav.setframerate(probkowanie) #(częstotliwość próbkowania)
    file_wav.writeframes(surowe_bajty)