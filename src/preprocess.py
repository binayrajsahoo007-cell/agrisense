from torchvision import transforms
from torchvision import datasets
from torch.utils.data import random_split, DataLoader
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import models

data_dir = "data/PlantVillage"

# --- Separate transforms: augmentation ONLY for training ---
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# --- Load dataset once (untransformed) just to get consistent split indices ---
full_dataset = datasets.ImageFolder(root=data_dir)
print("Number of images:", len(full_dataset))
print("Classes found:", full_dataset.classes)

train_size = int(0.8 * len(full_dataset))
val_size = len(full_dataset) - train_size

train_subset, val_subset = random_split(full_dataset, [train_size, val_size])

# Wrap subsets with the correct transform applied
train_dataset = datasets.ImageFolder(root=data_dir, transform=train_transform)
val_dataset = datasets.ImageFolder(root=data_dir, transform=val_transform)

train_dataset = torch.utils.data.Subset(train_dataset, train_subset.indices)
val_dataset = torch.utils.data.Subset(val_dataset, val_subset.indices)

train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)

print("Train size:", len(train_dataset))
print("Val size:", len(val_dataset))

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

model = models.resnet18(weights="IMAGENET1K_V1")

# --- Freeze everything first ---
for param in model.parameters():
    param.requires_grad = False

# --- Unfreeze only layer4 (lighter than layer3+layer4, better for CPU) ---
for param in model.layer4.parameters():
    param.requires_grad = True

num_classes = len(full_dataset.classes)
model.fc = nn.Linear(model.fc.in_features, num_classes)
model.fc.requires_grad_(True)  # new layer always trainable

model = model.to(device)
print(model.fc)

criterion = nn.CrossEntropyLoss()

# --- Only optimize the parameters that require grad ---
trainable_params = [p for p in model.parameters() if p.requires_grad]
optimizer = optim.Adam(trainable_params, lr=1e-4)

# --- LR scheduler: reduce LR every 4 epochs (shorter run) ---
scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=4, gamma=0.1)

num_epochs = 8

for epoch in range(num_epochs):
    model.train()
    running_loss = 0.0

    for images, labels in train_loader:
        images, labels = images.to(device), labels.to(device)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        running_loss += loss.item()

    scheduler.step()
    avg_loss = running_loss / len(train_loader)

    # --- Validation after every epoch ---
    model.eval()
    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            _, predicted = torch.max(outputs, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()

    val_accuracy = 100 * correct / total
    print(f"Epoch [{epoch+1}/{num_epochs}], Loss: {avg_loss:.4f}, Val Accuracy: {val_accuracy:.2f}%")
    torch.save(model.state_dict(), "crop_disease_model.pth")
torch.save(model.state_dict(), "crop_disease_model.pth")
print("Model saved as crop_disease_model.pth")

