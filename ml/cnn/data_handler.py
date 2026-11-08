import json
import os
import numpy as np
from torch.utils.data import Dataset #zbior danych ma mieć __len__ i __getitem__
from scipy.io import wavfile
import torch 
import torchaudio
SAMPLE_RATE = 16000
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
        return samples_under_idx


