import torch
import torch.optim as optim
import torch.nn as nn
from torch.utils.data import DataLoader
from cnn_model import AudioNet
from data_handler import DataHandler

train_loader = DataLoader(DataHandler("train"), batch_size=32, shuffle=True)
val_loader   = DataLoader(DataHandler("val"),   batch_size=32)

# wybór urządzenia (najlepiej CUDA (GPU))
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

audionet = AudioNet().to(device)

# kryterium i optymalizator
criterion = nn.CrossEntropyLoss()
optimizer = optim.AdamW(audionet.parameters(), lr=0.001, weight_decay=1e-4)


best_val_loss = float('inf') # zmienna zapisująca najlepsze rezultaty (później zapisywana do pliku)
epochs = 10
for epoch in range(epochs):
    audionet.train() # aktywuje BatchNorm i Dropout w trybie uczenia
    running_loss = 0.0
    correct = 0
    total = 0

    for i, data in enumerate(train_loader, 0):
        inputs, labels = data
        inputs = inputs.to(device)
        labels = labels.to(device)

        # zerowanie gradientów
        optimizer.zero_grad()

        # przejście w przód + strata
        train_outputs = audionet(inputs)
        train_loss = criterion(train_outputs, labels)

        # propagacja wsteczna + krok optymalizatora 
        train_loss.backward()
        optimizer.step()

        # zliczanie metryk
        running_loss += train_loss.item() * inputs.size(0)
        _, predicted = train_outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()

        # logowanie co 50 batchy
        if (i + 1) % 50 == 0:
            step_acc = 100. * correct / total
            step_loss = running_loss / total
            print(f"(trening) Epoka [{epoch + 1}/{epochs}], Krok [{i + 1}/{len(train_loader)}] | Loss: {step_loss:.4f} | Acc: {step_acc:.2f}%")

    audionet.eval() # aktywacja trybu ewaluacji
    val_running_loss = 0.0
    val_correct = 0
    val_total = 0
    with torch.no_grad():
        for i, data in enumerate(val_loader, 0):
            inputs, labels = data
            inputs = inputs.to(device)
            labels = labels.to(device)

            val_outputs = audionet(inputs)
            val_loss = criterion(val_outputs, labels)

            val_running_loss += val_loss.item() * inputs.size(0)
            _, predicted = val_outputs.max(1)
            val_total += labels.size(0)
            val_correct += predicted.eq(labels).sum().item()
    
    # podsumowanie epoki uczenia maszynowego
    train_epoch_loss = running_loss / total
    train_epoch_acc = 100. * correct / total
    print(f"trening --> Koniec Epoki {epoch + 1} | Średnia Strata: {train_epoch_loss:.4f} | Dokładność: {train_epoch_acc:.2f}%\n")

    val_epoch_loss = val_running_loss / val_total
    val_epoch_acc = 100. * val_correct / val_total
    print(f"walidacja --> Koniec Epoki {epoch + 1} | Średnia Strata: {val_epoch_loss:.4f} | Dokładność: {val_epoch_acc:.2f}%\n")
    
    if val_epoch_loss < best_val_loss:
        best_val_loss = val_epoch_loss
        torch.save(audionet.state_dict(), "cnn/best_results.pt")
        print("! Nadpisano best_results !")

print('Finished Training')