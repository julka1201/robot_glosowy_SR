import torch.nn as nn
import torch.nn.functional as F

class AudioNet(nn.Module):
    def __init__(self, num_classes=7): #<-! WAŻNE num_classes musi być równa liczbie klas !
        super(AudioNet, self).__init__()

        # Warstwy konwulacyjne. Pierwsza przyjmuje spektrogram (1 kanał),
        # stosuje filtr o rozmiarze 5x5, zwraca 6 map cech 
        self.conv1 = nn.Conv2d(1, 6, kernel_size=5, padding=2)
        self.bn1 = nn.BatchNorm2d(num_features=6)
        self.pool = nn.MaxPool2d(2, 2)      # <- Warstwa redukująca wymiary w oknie 2x2, krok 2
        self.conv2 = nn.Conv2d(6, 16, kernel_size=5, padding=2)
        self.bn2 = nn.BatchNorm2d(num_features=16)

        # Warstwy w pełni połączone (liniowe)
        self.fc1 = nn.Linear(16 * 12 * 3, 120)
        self.dropout = nn.Dropout(p=0.3)
        self.fc2 = nn.Linear(120, 84)
        self.fc3 = nn.Linear(84, num_classes)

    def forward(self, x):
        # funkcja ReLU zeruje wartości ujemne

        x = self.pool(F.relu(self.bn1(self.conv1(x))))
        x = self.pool(F.relu(self.bn2(self.conv2(x))))

        x = x.view(-1, 16 * 12 * 3)

        x = self.dropout(F.relu(self.fc1(x)))
        x = self.dropout(F.relu(self.fc2(x)))
        x = self.fc3(x)
        
        return x