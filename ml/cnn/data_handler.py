import json
import os
import numpy as np
from torch.utils.data import Dataset #zbior danych ma mieć __len__ i __getitem__
from scipy.io import wavfile
import torch 
import torchaudio.transforms as T
SAMPLE_RATE = 16000
N_MFCC = 13 #liczba współczynników liczonych dla każdej ramki, czyli liczba kolumn macierzy
WIN_LENGTH = 512 #długość ramki w próbkach
N_FFT = 512 #liczba próbek, z których robi się FFT (tu cała ramka więc też 512)
HOP_LENGTH = 320 #krok, przesunięcie między kolejnymi ramkami w próbkach
N_MELS = 40 #liczba filtrów mel, czyli liczba wierszy macierzy
F_MIN = 20 #Poniżej nie ma nic z mowy, tylko szumy mikrofonu i stałe przesunięcie sygnału
F_MAX = 4000 #do tego zakresu mieści się większość informacji, po której rozpoznajem się głoski, jest 40 filtrów, więc lepiej je zagęścić tam gdzie jest sens
melkwargs_dict={"n_fft": N_FFT, "win_length": WIN_LENGTH, "hop_length": HOP_LENGTH, "n_mels": N_MELS, "f_min": F_MIN, "f_max": F_MAX, "center" : False, "mel_scale": "htk", "norm": None, "power":2.0}

#STAŁA KOLEJNOŚĆ KLAS OD TEGO MOMENTU !!!!!!!
commands_dict={"forward": 0, "backward": 1, "stop": 2, "left":3, "right":4, "others":5, "_silence_pieces_from_script_":6}
class DataHandler (Dataset):
    def __init__(self, set_type):
        self.set_type=set_type #set_type mówi, który klucz z JSON-a ma zostać wczytany (“train”, “val” albo “test”)
        ml_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) #odcninanie po kolei ze sciezki ostatnich elementow przez os.path.dirname
        self.data_prep_dir = ml_dir + "/data_prep"
        json_path=self.data_prep_dir+"/podzial_danych.json"
        with open (json_path) as f:
            dane = json.load(f) #cały słownik
        self.list_of_files_under_set_key_in_dict=dane[self.set_type] #nazwy plików spod klucza bedacego nazwa zbioru
        self.mfcc_transform=T.MFCC(SAMPLE_RATE, N_MFCC, log_mels = True, melkwargs=melkwargs_dict) #tworzy obiekt, który zna już wszystkie ustawienia, czyli ile ramek, jakie filtry, ile współczynników
    def __len__ (self):
        return len(self.list_of_files_under_set_key_in_dict)

    #na razie podaje probki jednego nagrania, nieobrobione w zaden sposob poki co
    #DOCELOWO: wczytanie wav, dopelnienie do 16000, MFCC, zamiana na tensor, etykieta z nazwy folderu, return (mfcc, label).
    def __getitem__ (self, idx): #idx podaje DataLoader, ta metoda ma zwrócić tabelę MFCC 49x13 dla pliku o indeksie idx pod kluczem w słowniku, dla którego jest wywoływana cała klasa oraz etykietę tej klasy
        path_of_idx_file=self.data_prep_dir+"/data/"+self.list_of_files_under_set_key_in_dict[idx] #bo json ma w nazwach plików lokalizację względną np right/naaaazwaaa.wav
        samples_under_idx=wavfile.read(path_of_idx_file)[1] #zwraca tablice numpy, ktora jest stałej długości, nie można jej rozszerzyc jak zwykłej listy

        #DOPEŁNIENIE DO 16000 I RZUTOWANIE Z INT16 (samples_under_idx) NA FLOAT32, BO TEGO WYMAGAJĄ WAGI W AUDIONET
        if len(samples_under_idx) < SAMPLE_RATE:
            samples_under_idx_after = np.pad(samples_under_idx, (0, SAMPLE_RATE-len(samples_under_idx)), mode='constant').astype(np.float32)
        elif len(samples_under_idx) > SAMPLE_RATE:
            samples_under_idx_after=samples_under_idx[:SAMPLE_RATE].astype(np.float32)
        else:
            samples_under_idx_after=samples_under_idx.astype(np.float32)

        #DZIELENIE PRZEZ 32768, ŻEBY WSZYSTKO MIEŚCIŁO SIĘ W PRZEDZIALE OD -1 DO 1 (MFCC WYMAGA LICZB UŁAMKOWYCH PLUS STABILNIEJ DLA SIECI, BY UCZYŁA SIĘ NA WARTOŚCIACH RZĘDU JEDNOŚCI)
        #bo jako że Google Speech Commands ma nagrania w 16 bitach, wartość pojedynczej próbki może mieć max taki rozmiar, jaki pozwala ten 16 bitowy zapis.
        #16 = 65536, a podzielone symetrycznie wokół zera daje to zakres od −32768 do +32767, czyli największe możliwe wychylenie to 32768
        final_samples_under_idx=samples_under_idx_after/32768
        command_name=os.path.dirname(self.list_of_files_under_set_key_in_dict [idx])
        if command_name in commands_dict:
            command_label=commands_dict[command_name]
        else: 
            command_label=5
        tensor = torch.from_numpy(final_samples_under_idx) # robi z tablicy numpy (16000) tensor, bo tego wymaga MFCC
        mfcc = self.mfcc_transform(tensor) # powstała macierz jest 49 x 13, bo w nagraniu jest 49 (nachodzących na siebie) ramek po 512 próbek każda i dla każdej takiej ramki jest 13 współczynników
        mfcc = mfcc.transpose(0, 1) # (49, 13)
        mfcc = mfcc.unsqueeze(0) # (1, 49, 13) bo tego wymaga nn.Conv2d, które oczekuje danych: (batch, kanały, wysokość, szerokość), kanał 1 bo macierz MFCC jest jak obraz czarno-biały, batch dokleja DataLoader
        return mfcc, command_label


#TESTY
#jeśli wyjdzie dla wszystkich 49 wierszy to znaczy, że próbki zostały prawidłowo dopełnione do 16000
#ds = DataHandler("train")
#x, y = ds[0]
#if __name__ == "__main__":
#    ds = DataHandler("train")
#    for i in range(len(ds)):
#        x, y = ds[i]
#        assert x.shape == (1, 49, 13) and torch.isfinite(x).all(), i
#    print("wszystkie OK")
#wszystkie OK 

#ds = DataHandler("train")
#x, y = ds[0]
#if __name__ == "__main__":
#    ds = DataHandler("test")
#    for i in range(len(ds)):
#        x, y = ds[i]
#        assert x.shape == (1, 49, 13) and torch.isfinite(x).all(), i
#    print("wszystkie OK")
#wszystkie OK

#ds = DataHandler("val")
#x, y = ds[0]
#if __name__ == "__main__":
#    ds = DataHandler("train")
#    for i in range(len(ds)):
#        x, y = ds[i]
#        assert x.shape == (1, 49, 13) and torch.isfinite(x).all(), i
#    print("wszystkie OK")
#wszystkie OK