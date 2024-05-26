import pandas as pd
import torchmetrics
from customDataset import *
from utilsEmbedding import *
from sklearn.model_selection import train_test_split
from GRUNN import *
from trainTestUtils import *

device = ("cuda" if torch.cuda.is_available() else "cpu")
# pd.set_option("display.max_colwidth", None)


# Load and Clean Dataset
df = pd.read_csv("rawCSV-OHE.csv")
df["Paragraphs"] = df["Paragraphs"].str.lower()
df["Paragraphs"] = df["Paragraphs"].apply(lambda s: removePunct(s))
df["Paragraphs"] = df["Paragraphs"].apply(lambda s: removeStopWords(s))
df["Paragraphs"] = df["Paragraphs"].apply(lambda s: padParagraph(s, 50))
print(df.head())
# df["CleanParas"] = df["CleanParas"].apply(lambda s: correctSpellings(s))
# print(df[["CleanParas", "Paragraphs"]].head())


# Split DataFrame into Training and Testing
trainDF, testDF = train_test_split(df, train_size=0.8, random_state=3)

# Hyper-Parameters
# input_size = 100 * 181
input_size = 100  # Embedded Word Vector size
sequence_len = 50  # N° words per Paragraph
batch_size = 10  # 10 Paragraphs per Batch
hidden_size = 128
num_layers = 3
num_classes = 40
lr = 0.001
epochs = 2


# Load GloVe and Custom Dataset for Training and Testing
gloveEmbedding = getGloveEmbdedding()
trainDataset = GutendexDataset(df=trainDF, gloveEmbedding=gloveEmbedding, vectorizer=vectorizer)
testDataset = GutendexDataset(df=testDF, gloveEmbedding=gloveEmbedding, vectorizer=vectorizer)
trainLoader = DataLoader(trainDataset, batch_size=batch_size, shuffle=True)
testLoader = DataLoader(testDataset, batch_size=batch_size, shuffle=False)


# Create GRU Object
grunn = GRUNN(input_size=input_size, hidden_size=hidden_size, num_layers=num_layers, num_classes=num_classes, device=device)


# Create Training Loop using Lightning for Better Performance
trainer = L.Trainer(max_epochs=epochs)
trainer.fit(grunn, trainLoader)


# Evaluate the model
evalModel(grunn, testLoader, device)
