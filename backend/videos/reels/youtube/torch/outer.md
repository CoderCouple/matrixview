# PyTorch: outer

## Title (pick one; first = recommended)

1. torch.outer in 60 seconds: (3,) and (4,) make (3, 4) #Shorts  (recommended)
2. The outer product, visualized: a multiplication table #Shorts
3. a * b is NOT the outer product in PyTorch #Shorts

## Description

```
How torch.outer works: every element of a multiplies every element of b, filling a table with one row per element of a and one column per element of b, so (3,) and (4,) give (3, 4). Nothing is summed, the lengths don't have to match, and a[:, None] * b builds the same table by broadcasting.

Quiz: a.shape == (3,), b.shape == (4,). What is torch.outer(a, b).shape?
A) (), one number  B) (4, 3)  C) (3, 4)  D) an error
(answer in the video)

Gotcha: a * b is not outer. a * b → error: sizes 3 and 4 clash; a[:, None] * b → same as outer: (3, 4).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/linear-algebra/outer?tab=animate

torch.outer(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.outer, outer product, pytorch, multiplication table, broadcasting, tensor shapes, linear algebra, vectors, pytorch tutorial, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: a.shape == (3,), b.shape == (4,). What is torch.outer(a, b).shape? A) (), one number  B) (4, 3)  C) (3, 4)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/outer.jpg
- Video: frontend/public/reels/torch/outer.mp4
