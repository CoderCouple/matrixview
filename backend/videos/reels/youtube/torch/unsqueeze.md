# PyTorch: unsqueeze

## Title (pick one; first = recommended)

1. torch.unsqueeze in 60 seconds: (3,) to (3, 1) #Shorts  (recommended)
2. unsqueeze(0) vs unsqueeze(1): row or column? #Shorts
3. Add a size-1 dimension with torch.unsqueeze #Shorts

## Description

```
How torch.unsqueeze works: it inserts a new axis of size one at position dim without changing any values. A (3,) vector becomes a (3, 1) column with dim=1, or a (1, 3) row with dim=0, and it is a view.

Quiz: v has shape (5,). Which line gives shape (5, 1)?
A) v.unsqueeze(0)  B) v.unsqueeze(1)  C) v.reshape(1, 5)
(answer in the video)

Gotcha: dim 0: a row. dim 1: a column. x.unsqueeze(0) → shape (1, 3): a row; x.unsqueeze(1) → shape (3, 1): a column.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/unsqueeze?tab=animate

torch.unsqueeze(x, 1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.unsqueeze, unsqueeze, add dimension, size-1 axis, broadcasting, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: v has shape (5,). Which line gives shape (5, 1)? A) v.unsqueeze(0)  B) v.unsqueeze(1)  C) v.reshape(1, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/unsqueeze.jpg
- Video: frontend/public/reels/torch/unsqueeze.mp4
