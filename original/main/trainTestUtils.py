import torch
def evalModel(model, testLoader, device):
    model.eval()
    correct = 0
    total = 0
    with torch.no_grad():
        for paras, authors in testLoader:
            paras, authors = paras.to(device), authors.to(device)
            outputs = model(paras)
            _, predicted = torch.max(outputs.data, 1)
            _, authorsMax = torch.max(authors, 1)
            total += authors.size(0)
            correct += (predicted == authorsMax).sum().item()
    accuracy = 100 * correct / total
    print(f"Accuracy of the model on Test Data: {accuracy:.2f}")
