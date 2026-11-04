import json
import os
from torch.utils.data import Dataset #zbior danych ma mieć __len__ i __getitem__
from scipy.io import wavfile
class DataHandler (Dataset):
    def __init__(self, set_type):
        self.set_type=set_type
        ml_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) #odcninanie po kolei ze sciezki ostatnich elementow przez os.path.dirname
        self.data_prep_dir = ml_dir + "/data_prep"
        json_path=self.data_prep_dir+"/podzial_danych.json"
        with open (json_path) as f:
            dane = json.load(f) #cały słownik
        self.list_of_files_under_set_key_in_dict=dane[self.set_type]
    def __len__ (self):
        return len(self.list_of_files_under_set_key_in_dict)

    #na razie podaje probki jednego nagrania, nieobrobione w zaden sposob poki co
    #DOCELOWO: wczytanie wav, dopelnienie do 16000, MFCC, zamiana na tensor, etykieta z nazwy folderu, return (mfcc, label).
    def __getitem__ (self, idx): #idx podaje DataLoader
        path_of_idx_file=self.data_prep_dir+"/data/"+self.list_of_files_under_set_key_in_dict[idx] #bo json ma w nazwach plików lokalizację względną np right/naaaazwaaa.wav
        sample_under_idx=wavfile.read(path_of_idx_file)[1]
        return sample_under_idx

