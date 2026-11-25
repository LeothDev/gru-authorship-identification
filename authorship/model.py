"""The team's two-layer GRU and last-timestep linear classifier."""

import lightning as L
import torch
from torch import nn


class GRUNN(L.LightningModule):
    def __init__(self, input_size=100, hidden_size=128, num_layers=2, num_classes=40, lr=0.001):
        super().__init__()
        self.save_hyperparameters()
        self.gru = nn.GRU(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, num_classes)

    def forward(self, x):
        # Omitted h0 defaults to zeros on the input's device.
        out, _ = self.gru(x)
        return self.fc(out[:, -1, :])

    def training_step(self, batch, batch_idx):
        paragraphs, authors = batch
        outputs = self(paragraphs)
        loss = nn.functional.cross_entropy(outputs, authors)
        accuracy = (outputs.argmax(dim=1) == authors).float().mean()
        self.log_dict({"train_loss": loss, "train_accuracy": accuracy},
                      on_step=False, on_epoch=True, prog_bar=True, batch_size=len(authors))
        return loss

    def configure_optimizers(self):
        return torch.optim.Adam(self.parameters(), lr=self.hparams.lr)
