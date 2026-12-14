# PyTorch: cumsum

## Title (pick one; first = recommended)

1. torch.cumsum in 60 seconds: a running total, visualized #Shorts  (recommended)
2. torch.cumsum keeps the shape: (2, 4) in, (2, 4) out #Shorts
3. torch.cumsum without dim is an error! #Shorts

## Description

```
How torch.cumsum works: it walks along a dimension keeping a running total, so each output is the sum of everything up to that position. Nothing collapses, so a (2, 4) tensor gives a (2, 4) result, and the last entry of each row is that row's sum. Unlike NumPy, dim is required.

Quiz: x is (2, 4). What shape is torch.cumsum(x, dim=1)?
A) (2,)  B) (4,)  C) (2, 4)  D) (8,)
(answer in the video)

Gotcha: No dim? It's an error. torch.cumsum(x) → TypeError: missing dim; torch.cumsum(x, dim=1) → per row, shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/cumsum?tab=animate

torch.cumsum(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.cumsum, cumsum, cumulative sum, running total, prefix sum, pytorch, tensor shapes, pytorch tutorial, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 4). What shape is torch.cumsum(x, dim=1)? A) (2,)  B) (4,)  C) (2, 4)  D) (8,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/cumsum.jpg
- Video: frontend/public/reels/torch/cumsum.mp4
