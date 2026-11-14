import torch
import torch.nn as nn
from cnn_model import AudioNet
from torch.utils.data import DataLoader
from data_handler import DataHandler
from sklearn.metrics import confusion_matrix, classification_report

test_loader  = DataLoader(DataHandler("test"),  batch_size=32)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

audionet = AudioNet().to(device)
criterion = nn.CrossEntropyLoss()

# załadowanie z pliku najlepeszej konfiguracji modelu (uzyskanej wcześniej poprzez cnn_training)
audionet.load_state_dict(torch.load("cnn/best_results.pt", map_location=device, weights_only=True))

# przejście w tryb ewaluacji
audionet.eval()

test_running_loss = 0.0
test_correct = 0
test_total = 0

# wymagane do confusion matrix
all_preds = []
all_labels = []

# pętla analogiczna jak w przypadku pętli walidacyjnej wewnątz cnn_training
with torch.no_grad():
    for i, data in enumerate(test_loader, 0):
        inputs, labels = data
        inputs = inputs.to(device)
        labels = labels.to(device)

        outputs = audionet(inputs)
        loss = criterion(outputs, labels)


        test_running_loss += loss.item() * inputs.size(0)
        _, predicted = outputs.max(1)
        test_total += labels.size(0)
        test_correct += predicted.eq(labels).sum().item()

        all_preds.extend(predicted.cpu().numpy())
        all_labels.extend(labels.cpu().numpy())

test_loss = test_running_loss / test_total
test_acc = 100. * test_correct / test_total

print(f"Wyniki testu | Średnia Strata: {test_loss:.4f} | Dokładność: {test_acc:.2f}%\n")
print(confusion_matrix(all_labels, all_preds))

target_names = ["forward", "backward", "stop", "left", "right", "others", "silence"]
print(classification_report(all_labels, all_preds, target_names=target_names))