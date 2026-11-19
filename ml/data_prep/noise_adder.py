import random
import json
import os
from scipy.io import wavfile
import numpy as np

# W tym pliku inspirowałem się przede wszystkim już napisanymi 
# konstrukcjami wewnątrz dataset_split.py oraz data_handler.py.

random.seed(1)

SAMPLE_RATE = 16000
SNR_LEVELS = [20, 10, 5, 0] # poziomy SNR (Signal (to) Noise Ratio)

this_file_loc = os.path.dirname(os.path.abspath(__file__))

with open (this_file_loc+"/podzial_danych.json") as f:
    split_data = json.load(f)

path_to_noise = this_file_loc+"/data/_background_noise_"

noise_files_names_set = sorted(set(os.listdir(path_to_noise))-{"README.md"})

# pętla pobierająca plik .wav z _background_noise_ i dzieląca go
# proporcjach 80%, 10%, 10% (jak w dataset_split)
noise_pools = {"train": [], "val": [], "test": []}
for i in noise_files_names_set:
    samples = wavfile.read(path_to_noise+"/"+i)[1]

    samples_normed = samples.astype(np.float32) / 32768.0

    samp_alt_nrm_len = len(samples_normed)

    noise_pools["train"].append(samples_normed[0 : int(0.8 * samp_alt_nrm_len)])
    noise_pools["val"].append(samples_normed[int(0.8 * samp_alt_nrm_len) : int(0.9 * samp_alt_nrm_len)])
    noise_pools["test"].append(samples_normed[int(0.9 * samp_alt_nrm_len) : int(samp_alt_nrm_len)])


# pomocnicza funkcja do faktycznego dodawania szumu
def add_noise(signal_int16:np.int16, noise_pool:list, snr_db):
    
    # najpierw zamieniamy sygnał z int16 na unormowany float32,
    # przycinamy lub wypełniamy zerami do 16000 próbek
    if len(signal_int16) < SAMPLE_RATE:
        signal_float32 = (np.pad(signal_int16, (0, SAMPLE_RATE-len(signal_int16)), mode='constant').astype(np.float32)) / 32768.0
    elif len(signal_int16) > SAMPLE_RATE:
        signal_float32 = (signal_int16[:SAMPLE_RATE].astype(np.float32)) / 32768.0
    else:
        signal_float32 = (signal_int16.astype(np.float32)) / 32768.0

    # wybieramy losowy szum i losowy początek szumu. tworzymy noise_chunk
    noise = random.choice(noise_pool)
    start = random.randint(0, len(noise) - SAMPLE_RATE)
    noise_chunk = noise[start : start + SAMPLE_RATE]

    # obliczamy rms dla sygnału i szumu
    rms_sig = np.sqrt(np.mean(signal_float32**2) + 1e-8)
    rms_noise = np.sqrt(np.mean(noise_chunk**2) + 1e-8)

    # obliczamy skalę szumu
    scale = rms_sig / (rms_noise * 10**(snr_db/20))

    # zwracamy zaszumiony sygnał (zamieniony z powroten na nieunormowany int16)
    noisy = ((np.clip(signal_float32 + scale * noise_chunk, -1.0, 1.0)) * 32767).astype(np.int16)
    return noisy

# pętla zaszumiająca
for set_type in ["train", "val", "test"]:
    new_noisy_files = []

    for rel_path in split_data[set_type]:
        # pomijamy ciszę i już wcześniej zaszumione pliki
        if (os.path.dirname(rel_path) == "_silence_pieces_from_script_"): continue
        if (os.path.basename(rel_path).startswith("noisy_")): continue

        signal_path = this_file_loc + "/data/" + rel_path
        signal = wavfile.read(signal_path)[1]

        snr = random.choice(SNR_LEVELS)
        noisy_signal = add_noise(signal, noise_pools[set_type], snr)

        # tworzymy ścieżki dla nowych zaszumionych plików
        folder, filename = os.path.split(rel_path)
        new_rel_path = f"{folder}/noisy_{snr}dB_{filename}"
        new_full_path = this_file_loc + "/data/" + new_rel_path
        
        wavfile.write(new_full_path, SAMPLE_RATE, noisy_signal)

        new_noisy_files.append(new_rel_path)

    split_data[set_type].extend(new_noisy_files)

# nadpisujemy plik podzial_danych.json
save_path = this_file_loc + "/podzial_danych.json"
with open(save_path, "w") as f:
    json.dump(split_data, f, indent=4)

print(f"Liczebność: Train: {len(split_data["train"])}; Val: {len(split_data["val"])}; Test: {len(split_data["test"])}")