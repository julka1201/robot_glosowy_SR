import torch
import os
import torch.optim as optim
import torch.nn as nn
from torch.utils.data import DataLoader
from ml.cnn.cnn_model import AudioNet
from ml.cnn.data_handler import DataHandler

train_loader = DataLoader(DataHandler("train"), batch_size=32, shuffle=True)
val_loader   = DataLoader(DataHandler("val"),   batch_size=32)
test_loader  = DataLoader(DataHandler("test"),  batch_size=32)

# wybór urządzenia (najlepiej CUDA (GPU))
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

audionet = AudioNet().to(device)

# kryterium i optymalizator
criterion = nn.CrossEntropyLoss()
optimizer = optim.AdamW(audionet.parameters(), lr=0.001, weight_decay=1e-4)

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
        outputs = audionet(inputs)
        loss = criterion(outputs, labels)

        # propagacja wsteczna + krok optymalizatora 
        loss.backward()
        optimizer.step()

        # zliczanie metryk
        running_loss += loss.item() * inputs.size(0)
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()

        # logowanie co 50 batchy
        if (i + 1) % 50 == 0:
            step_acc = 100. * correct / total
            step_loss = running_loss / total
            print(f"Epoka [{epoch + 1}/{epochs}], Krok [{i + 1}/{len(train_loader)}] | Loss: {step_loss:.4f} | Acc: {step_acc:.2f}%")

    # podsumowanie uczenia maszynowego
    epoch_loss = running_loss / total
    epoch_acc = 100. * correct / total
    print(f"--> Koniec Epoki {epoch + 1} | Średnia Strata: {epoch_loss:.4f} | Dokładność: {epoch_acc:.2f}%\n")

print('Finished Training')