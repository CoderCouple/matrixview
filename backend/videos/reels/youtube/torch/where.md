# PyTorch: where

## Title (pick one; first = recommended)

1. torch.where in 60 seconds: an if/else for every element #Shorts  (recommended)
2. torch.where visualized: True takes x, False takes y #Shorts
3. torch.where with one argument returns indices! #Shorts

## Description

```
How torch.where works: where cond is True the result takes the value from x, where it is False from y. cond, x and y broadcast together, lined up from the right, so (2, 4), (2, 4) and (4,) give a (2, 4) result. With only one argument, torch.where returns a tuple of index tensors instead.

Quiz: When c is False, where does a cell of torch.where(c, a, b) come from?
A) a  B) b  C) It becomes 0  D) It becomes nan
(answer in the video)

Gotcha: One argument? You get indices. torch.where(cond, x, y) → values, shape (2, 4); torch.where(cond) → a tuple of index tensors.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/where?tab=animate

torch.where(cond, x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.where, pytorch where, conditional selection, boolean mask, broadcasting, tensor shapes, pytorch, nonzero, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: When c is False, where does a cell of torch.where(c, a, b) come from? A) a  B) b  C) It becomes 0  D) It becomes nan Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/where.jpg
- Video: frontend/public/reels/torch/where.mp4
