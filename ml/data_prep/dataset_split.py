import json
import os #do otwierania folderów
import random
from scipy.io import wavfile #do wczytania pliku wav jako liczbe próbek
SAMPLE_RATE = 16000   # 1 s = 16000 próbek
random.seed(1)
#program bedzie zwracał słownik (.json), w którym kluczami będą "train", "val", "test"
#dla "train" wartościami będzie zbiór oryginalnych nagrań w /data + ok tyle samo plików "inne" z 13 losowych folderów
#dla "val" i "test": pliki 5 komend docelowych z validation_list.txt i testing_list.txt + wylosowane inne (tyle co przeciętna komenda)

split_dict={"train": None, "val": None, "test": None}
data_path = '/data' #ścieżka do zbioru danych
this_file_loc = os.path.dirname(os.path.abspath(__file__)) #najwyższy jest folder /data_prep
name_of_file_with_val="/validation_list.txt"
name_of_file_with_test="/testing_list.txt"
silence_path=this_file_loc+data_path+"/_silence_pieces_from_script_"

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
    set_of_names_of_files_in=os.listdir(real_folder_path)
    for j in set_of_names_of_files_in:
        if (i+"/"+j) not in validation and (i+"/"+j) not in testing:
            train.add(i+"/"+j)
    del (set_of_names_of_files_in)
files_for_one_command_in_train=len(train)//len(target_commands)
# print(files_for_one_command_in_train) 2353 = 13*181

#celuję w to, żeby plików od innych klas było tyle samo, co plików +/- w jednej klasie bazowej 
# WARTOŚĆ ŚREDNIA LICZBY PLIKÓW NA JEDNĄ KOMENDĘ W TRAIN to 2353 = 13*181)
#randomowo powybierać z randomowych folderów najlepiej 2353 plików
ignore_in_searching_for_others={"validation_list.txt", "testing_list.txt", "README.md", "LICENSE", "_background_noise_", ".DS_Store", "_silence_pieces_from_script_"}
list_of_others=sorted(set(os.listdir(this_file_loc+data_path))-set(target_commands)-ignore_in_searching_for_others) #sorted bo seed
#print(list_of_others)
#random_other_folders=random.sample(list_of_others, k=13)

#!!! WAŻNA ZMIANA !!! 
# zamiast losować 13 katalogów losuję mniej próbek (bo tylko 80 zamiast 181) ale ze WSZYSTKICH katalogów.
# ma to na celu zwiększyć różnorodność fonemów i poprawić dokładność klasy others
#!!! ------------ !!!
for i in list_of_others:
    real_folder_path=this_file_loc+data_path+"/"+i
    list_of_names_of_files_in=[j for j in sorted(os.listdir(real_folder_path)) if (i+"/"+j) not in validation and (i+"/"+j) not in testing] #nazwy plików z tego folderu, których nie ma w val ani w test (najpierw filtrowanie potem losowanie żeby zostało pełne 181)
    list_of_random_files_in = random.sample(list_of_names_of_files_in, k=min(80, len(list_of_names_of_files_in))) #randomowy wybór plików z tej klasy, najlepiej 181 ale zabezpieczam na wypadek jakby klasa nie miała tylu plików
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

def files_for_a_base_command (set_of_paths):
    commands = [p for p in sorted(set_of_paths) if p.split("/")[0] in target_commands] #sorted zwraca listę, taka sama kolejność przy każdym uruchomieniu
    other_words = [p for p in sorted(set_of_paths) if p.split("/")[0] in list_of_others]
    how_many_target_others = len(commands) // len(target_commands)  # tyle co przeciętna komenda
    return (how_many_target_others, commands, other_words)

def filter_split(set_of_paths):
    how_many_target_others, commands, other_words=files_for_a_base_command(set_of_paths)
    return commands + random.sample(other_words, min(how_many_target_others, len(other_words))) #zwraca listę

split_dict["val"]=filter_split(validation)
split_dict["test"]=filter_split(testing)
split_dict["train"]=sorted(train)


#obsłużenie ciszy będzie polegało na tym, że:
#   wszystkie pliki z background noise zostaną podzielone w czasie w stosunku 80 (train) :10 (validation): 10(testing)
#   potem pojedynczy fragment nagranie z background_noise:
#       będzie cięty z dopasowanym krokiem tak żeby jeden kawałek miał długość 1s = 16000 probek(kawałki będą nachodzić na siebie, bo potrzeba ich więcej, niż zmieści się bez nakładania), kawałków musi być tyle co plików na jedną komendę w test val i train

#potrzebna funkcja którą bedziemy wywolywac dla kazdego pliku w pętli która będzie ciąć plik według 
# wskazanych w pętli indeksów obliczając poterzebny krok dla danego z 3 zbiorów i od razu będzie 
# zapisywać te fragmenty do tego zbioru
testing_noise_set=set()
validation_noise_set=set()
train_noise_set=set()


def cut_the_file (a, b, m, samples_in_f, string_name_of_set, where_to_push, target_pieces):
    if string_name_of_set=="train":
        beginning=0
        end=a

    if string_name_of_set=="validation":
        beginning=a
        end=b

    if string_name_of_set=="testing":
        beginning=b
        end=len(samples_in_f)


    #liczba kawałków dla danego zbioru
    portion_of_file_for_that_set=samples_in_f[beginning:end] #cięcie pliku według próbek
    num_of_samples_in_that_file=len(portion_of_file_for_that_set)
    step=(num_of_samples_in_that_file-SAMPLE_RATE)//(target_pieces-1)

    for i in range (0, target_pieces): 
        piece_to_save=portion_of_file_for_that_set[i*step:i*step+SAMPLE_RATE]
        file_name = string_name_of_set+"_"+m[:-4]+"_"+ f"{i:04d}" + ".wav"
        full_path= silence_path + "/" + file_name
        relative_path= "_silence_pieces_from_script_" + "/" + file_name
        wavfile.write(full_path, SAMPLE_RATE, piece_to_save) #m obcięte z 4 ostatnich znaków bo zawiera nazwę pliku wraz z rozszerzeniem .wav, i:04d dopełnia numer kawałka zerami żeby pliki sortowały się poprawnie
        #nie where_to_push.add(piece_to_save) bo tablice numpy nie są hashowalne i nie mozna ich dodac do zbioru
        where_to_push.add(relative_path)



#wiadomo ile przypada plików na jedną komende w kazdym z tych 3 zbiorów i to ma być łączna liczba kawałków wszystkich plików ciszy wpadających do tego zbioru
noise_path=this_file_loc+data_path+"/_background_noise_"
set_of_names_of_files_in_noise_path=sorted(set(os.listdir(noise_path))-{"README.md"})
sum_of_samples_in_whole_noise_folder=0
for i in set_of_names_of_files_in_noise_path:
    samples_in_f=wavfile.read(noise_path+"/"+i)[1] #próbki w pliku, wavfile.read zwraca krotke (czestotliwosc probkowania, tablica próbek z pliku) i samo otwiera plik ze ścieżki i go zamyka
    number_of_samples_in_f=len(samples_in_f)
    sum_of_samples_in_whole_noise_folder+=number_of_samples_in_f
os.makedirs(silence_path, exist_ok=True)
for i in set_of_names_of_files_in_noise_path:
    samples_in_f=wavfile.read(noise_path+"/"+i)[1] #próbki w pliku, wavfile.read zwraca krotke (czestotliwosc probkowania, tablica próbek z pliku) i samo otwiera plik ze ścieżki i go zamyka
    number_of_samples_in_f=len(samples_in_f)    
    #kawałki dla pliku = cel dla zbioru*(próbki w tym pliku / suma próbek wszystkich plików), bo pliki mogą mieć różną długość, dlatego nie samo dzielenie przez liczbe plików
    train_target_number_of_samples_for_one_file=round(files_for_one_command_in_train*(number_of_samples_in_f/sum_of_samples_in_whole_noise_folder))
    val_target_number_of_samples_for_one_file=round(files_for_a_base_command(validation)[0]*(number_of_samples_in_f/sum_of_samples_in_whole_noise_folder))
    test_target_number_of_samples_for_one_file=round(files_for_a_base_command(testing)[0]*(number_of_samples_in_f/sum_of_samples_in_whole_noise_folder))
    a=int(number_of_samples_in_f*0.8)
    b=int(number_of_samples_in_f*0.9)
    for k,p,t in [("train", train_noise_set, train_target_number_of_samples_for_one_file), ("validation", validation_noise_set, val_target_number_of_samples_for_one_file), ("testing", testing_noise_set, test_target_number_of_samples_for_one_file)]:
        cut_the_file(a, b, i, samples_in_f, k, p, t)

split_dict["val"].extend(sorted(validation_noise_set))
split_dict["test"].extend(sorted(testing_noise_set))
split_dict["train"].extend(sorted(train_noise_set))

save_path = this_file_loc + "/podzial_danych.json"

with open(save_path, "w") as f:
    json.dump(split_dict, f, indent=4)
