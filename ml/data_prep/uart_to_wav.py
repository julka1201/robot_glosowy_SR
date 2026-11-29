#Format strumienia:
# -16 bitów ze znakiem, 
# -od najmłodszego bajtu (little-endian), 
# -jeden kanał, 
# -16 kHz, 
# -460 800 Bd, 
# -płytka zaczyna wysyłać po resecie
#NALEŻY NAJPIERW URUCHOMIĆ SKRYPT, A NSTĘPNIE NACISNĄĆ RESET NA PŁYTCE
import wave
import numpy as np
from scipy.io import wavfile
import os
import serial
import serial.tools.list_ports
import argparse
import sys

czas_trwania = 2.0
probkowanie = 16000
czestotliwosc= 1000
baund_rate=460800
this_file_loc = os.path.dirname(os.path.abspath(__file__))

"""
#testowa sinusoida
czas_trwania = 2.0
t = np.linspace(0, czas_trwania, int(probkowanie * czas_trwania), endpoint=False)
fala = np.sin(2 * np.pi * czestotliwosc * t)
# Dźwięk 16-bitowy to wartości z zakresu od -32768 do 32767 czyli mnozenie fali przez max wartosc, żeby osiagała każdą z tego przedziału
fala_16bit = (fala * 32767).astype('<i2') #i- l.całkowita ze znakiem , 2-l.bajtów na jedną liczbę (16 bitów), < - little-endian
surowe_bajty = fala_16bit.tobytes()
"""


#zapis surowych bajtów do pliku .wav
def bajty_na_wav(surowe_bajty, nazwa_pliku_wav):
    path = os.path.join(this_file_loc, nazwa_pliku_wav)
    with wave.open(path, "wb") as file_wav:
        file_wav.setnchannels(1) #liczba kanałów (mono)
        file_wav.setsampwidth(2) #(rozmiar próbki w bajtach; od −32 768 do +32 767 czyli 65 536=2 bajty) 
        file_wav.setframerate(probkowanie) #(częstotliwość próbkowania)
        file_wav.writeframes(surowe_bajty)

"""
bajty_na_wav(surowe_bajty, "nagranie_z_testowego_sinusa.wav")

#TEST CZY WSZYSTKO OK SIE ZAPISUJE
#path_test1 = os.path.join(this_file_loc, "nagranie_z_testowego_sinusa.wav")
#f_p_saved, saved_list_of_samples=wavfile.read (path_test1) #zwraca tablice probek w postaci liczb
#if np.array_equal(fala_16bit, saved_list_of_samples):
#    print("Zapisano poprawna tablice bajtow w pliku .wav")
#    if f_p_saved==probkowanie:
#        print("Zapisano poprawna czestotliwosc probkowania")
"""

#UWAGA!!!
#-DO TESTU MIKROFONU: czas=1s by porównać z MFCC
#-DO NAGRANIA SZUMU JAZDY: czas=60s (??? do ustalenia zeby train, val i test dostaly pociete fragmenty jednosekundowe - proporcja 80/10/10)



#!!!!! PRZYKŁAD URUCHOMIENIA SKRYPTU !!!!!
#python uart_to_wav.py 1 pierwsze_nagranie



parser = argparse.ArgumentParser(description="W terminalu należało będzie podać liczbę sekund nagrania i nazwę pliku docelowego .wav, by nie trzeba było tych parametrów za każdym razem zmieniać w kodzie.")
#liczba sekund
parser.add_argument("t", type=float)
#nazwa pliku docelowego .wav
parser.add_argument("nazwa_pliku")
args = parser.parse_args()
if not args.nazwa_pliku.endswith(".wav"):
    args.nazwa_pliku += ".wav"

dostepne_porty = serial.tools.list_ports.comports()
opis_portu_STM="STMicroelectronics STLink Virtual COM Port"
wykryty_port_STM=None
for port in dostepne_porty:
    if opis_portu_STM in port.description:
        wykryty_port_STM=port.device
        break
if wykryty_port_STM==None:
    sys.exit("Nie wykryto portu COM dla płytki")

oczekiwana_liczba_bajtow=int(args.t*probkowanie*2) #bajty= sekundy*16 000 próbek/s*2 B/próbkę
timeout=args.t+10 #+10 na nacisniecie resetu na płytce i jej start po resecie; timeout=limit czasu na cały odczyt
with serial.Serial(wykryty_port_STM, baund_rate, timeout=timeout) as port:
    port.reset_input_buffer() #oczyszczenie bufora
    print(f"Otwarto {wykryty_port_STM}. Naciśnij RESET na płytce.")
    odczytana_lista_bajtow=port.read(size=int(oczekiwana_liczba_bajtow))
if len(odczytana_lista_bajtow)!=oczekiwana_liczba_bajtow:
    sys.exit(f"Odebrano tylko {len(odczytana_lista_bajtow)} z {oczekiwana_liczba_bajtow}. Nagranie nie zostało zapisane.")
bajty_na_wav(odczytana_lista_bajtow, args.nazwa_pliku)
print(f"Poprawny odczyt! Do pliku {args.nazwa_pliku} zapisano {len(odczytana_lista_bajtow)} bajtów!")

"""
#TEST NA loop://
#bez paczkowaia zapychał się bufor; łącznie jest do wysłania i odbrania 2*16000*2=64000 bajtów
with serial.serial_for_url('loop://', timeout=1) as sztuczny_port:
    rozmiar_paczki=1024
    lista_bajtow_z_odpowiedzi=b"" #deklaracja tablicy bajtów
    for i in range(0, len(surowe_bajty), rozmiar_paczki):
        paczka=surowe_bajty[i:i+rozmiar_paczki]
        sztuczny_port.write(paczka)
        lista_bajtow_z_odpowiedzi+=sztuczny_port.read(size=len(paczka))
bajty_na_wav(lista_bajtow_z_odpowiedzi, "nagranie_z_testowego_sinusa_loop.wav")

#TEST CZY WSZYSTKO OK SIE ZAPISUJE
path_test2 = os.path.join(this_file_loc, "nagranie_z_testowego_sinusa_loop.wav")
f_p_saved, saved_list_of_samples=wavfile.read (path_test2) #zwraca tablice probek w postaci liczb
if np.array_equal(fala_16bit, saved_list_of_samples):
    print("Zapisano poprawna tablice bajtow w pliku .wav")
    if f_p_saved==probkowanie:
        print("Zapisano poprawna czestotliwosc probkowania")
#Zapisano poprawna tablice bajtow w pliku .wav
#Zapisano poprawna czestotliwosc probkowania
"""