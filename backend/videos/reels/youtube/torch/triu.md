# PyTorch: triu

## Title (pick one; first = recommended)

1. torch.triu in 60 seconds: keep the upper triangle #Shorts  (recommended)
2. torch.triu visualized: the look-ahead mask, cell by cell #Shorts
3. How many cells does triu(x, diagonal=1) keep? #Shorts

## Description

```
How torch.triu works: a cell keeps its value when its column minus its row is at least diagonal, and every other cell becomes 0. The shape never changes, and on a (4, 4) matrix diagonal=1 keeps 3 + 2 + 1 = 6 cells, the classic look-ahead mask.

Quiz: How many cells does torch.triu(x, diagonal=1) keep for a (4, 4) x?
A) 4  B) 6  C) 10  D) 16
(answer in the video)

Gotcha: Positive diagonal keeps less. torch.triu(x) → keeps the diagonal: 10 cells; torch.triu(x, diagonal=1) → strictly above: look-ahead mask.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/triu?tab=animate

torch.triu(x, diagonal=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.triu, triu, upper triangular, look-ahead mask, causal mask, transformer, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: How many cells does torch.triu(x, diagonal=1) keep for a (4, 4) x? A) 4  B) 6  C) 10  D) 16 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/triu.jpg
- Video: frontend/public/reels/torch/triu.mp4
