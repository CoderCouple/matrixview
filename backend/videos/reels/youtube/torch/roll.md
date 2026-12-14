# PyTorch: roll

## Title (pick one; first = recommended)

1. torch.roll in 60 seconds: a circular shift, visualized #Shorts  (recommended)
2. What is torch.roll([1, 2, 3, 4], -1)? #Shorts
3. torch.roll without dims flattens first! #Shorts

## Description

```
How torch.roll works: every element shifts along a dimension and whatever falls off the end wraps around to the other side, so the shape never changes. Without dims, torch.roll flattens the tensor first, so values leak from one row into the next.

Quiz: What is torch.roll(torch.tensor([1, 2, 3, 4]), -1)?
A) [4, 1, 2, 3]  B) [2, 3, 4, 1]  C) [2, 3, 4, 0]
(answer in the video)

Gotcha: No dims? It flattens first. torch.roll(x, 1, 1) → row 0: [3, 0, 1, 2]; torch.roll(x, 1) → row 0: [7, 0, 1, 2].

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/roll?tab=animate

torch.roll(x, 1, 1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.roll, pytorch roll, circular shift, wrap around, pytorch, tensor shapes, dims, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.roll(torch.tensor([1, 2, 3, 4]), -1)? A) [4, 1, 2, 3]  B) [2, 3, 4, 1]  C) [2, 3, 4, 0] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/roll.jpg
- Video: frontend/public/reels/torch/roll.mp4
