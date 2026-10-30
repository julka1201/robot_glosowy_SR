import json
import os #do otwierania folderów
import random
random.seed(1)
#program bedzie zwracał słownik (.json), w którym kluczami będą "train", "val", "test"
#dla "train" wartościami będzie zbiór oryginalnych nagrań w /data + ok 2000 plików "inne" z 16 losowych folderów
#dla "val" i "test": pliki 5 komend docelowych z validation_list.txt i testing_list.txt + wylosowane inne (tyle co przeciętna komenda)

split_dict={"train": None, "val": None, "test": None}
data_path = '/data' #ścieżka do zbioru danych
this_file_loc = os.path.dirname(os.path.abspath(__file__)) #najwyższy jest folder /data_prep
name_of_file_with_val="/validation_list.txt"
name_of_file_with_test="/testing_list.txt"

target_commands=["forward", "backward", "stop", "left", "right"]
train=set()

with open (this_file_loc+data_path+name_of_file_with_val) as f:
    validation = set(f.read().splitlines()) #splitlines zwraca listę więc rzutowanie


with open (this_file_loc+data_path+name_of_file_with_test) as f:
    testing = set((f.read().splitlines()))


#ścieżki w validation_list.txt i testing_list.txt mają format: "right/a69b9b3e_nohash_0.wav"
for i in target_commands:
    #this_folder_location+data+right
    real_folder_path=this_file_loc+data_path+"/"+i
    set_of_names_of_files_in=set(os.listdir(real_folder_path)) #rzutowanie na zbiór, bo listdir domyślnie zwraca listę, a zaraz będę sprawdzać "in"
    for j in set_of_names_of_files_in:
        if (i+"/"+j) not in validation and (i+"/"+j) not in testing:
            train.add(i+"/"+j)
    del (set_of_names_of_files_in)

#celuję w to, żeby plików od innych klas było tyle samo, co plików +/- w jednej klasie bazowej (wartość średnia to około 2000 czyli 16*125)
#randomowo powybierać z randomowych folderów najlepiej 2000 plików
ignore_in_searching_for_others={"validation_list.txt", "testing_list.txt", "README.md", "LICENSE", "_background_noise_", ".DS_Store"}
list_of_others=sorted(set(os.listdir(this_file_loc+data_path))-set(target_commands)-ignore_in_searching_for_others) #sorted bo seed
#print(list_of_others)
random_other_folders=random.sample(list_of_others, k=16)
for i in random_other_folders:
    real_folder_path=this_file_loc+data_path+"/"+i
    list_of_names_of_files_in=[j for j in sorted(os.listdir(real_folder_path)) if (i+"/"+j) not in validation and (i+"/"+j) not in testing] #nazwy plików z tego folderu, których nie ma w val ani w test (najpierw filtrowanie potem losowanie żeby zostało pełne 125)
    list_of_random_files_in = random.sample(list_of_names_of_files_in, k=min(125, len(list_of_names_of_files_in))) #randomowy wybór plików z tej klasy, najlepiej 125 ale zabezpieczam na wypadek jakby klasa nie miała tylu plików
    for j in list_of_random_files_in:
        train.add(i+"/"+j)
    del (list_of_names_of_files_in)
    del (list_of_random_files_in)


#test_counter_for_com=0
#test_counter_for_oth=0
#for i in testing:
#    if i.split("/")[0] in target_commands:
#        test_counter_for_com+=1
#    else:
#        test_counter_for_oth+=1
#print (test_counter_for_com, test_counter_for_oth) 
# 1539 plików komend (ok 1539/5 = 308 na jedną komendę) i 9466 plików "inne", czyli "inne" ma 9466/308 = 31 razy więcej plików niż jedna komenda, zbiór inne powinien mieć też ok 308 plików

#val_counter_for_com=0
#val_counter_for_oth=0
#for i in validation:
#    if i.split("/")[0] in target_commands:
#        val_counter_for_com+=1
#    else:
#        val_counter_for_oth+=1
#print (val_counter_for_com, val_counter_for_oth) 1364 8617
#potrzebne filtrowanie bo oba zbiory mają dysproporcję między liczbą plików na komendę a liczbą plików na innych słów

def filter_split(set_of_paths):
    commands = [p for p in sorted(set_of_paths) if p.split("/")[0] in target_commands]
    other_words = [p for p in sorted(set_of_paths) if p.split("/")[0] in list_of_others]
    how_many_target_others = len(commands) // len(target_commands)  # tyle co przeciętna komenda
    return commands + random.sample(other_words, min(how_many_target_others, len(other_words)))

split_dict["val"] = filter_split(validation)
split_dict["test"] = filter_split(testing)
split_dict["train"] = sorted(train)

save_path = this_file_loc + "/podzial_danych.json"

with open(save_path, "w") as f:
    json.dump(split_dict, f, indent=4)
