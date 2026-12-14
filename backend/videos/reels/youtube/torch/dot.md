# PyTorch: dot

## Title (pick one; first = recommended)

1. torch.dot in 60 seconds: multiply pairwise, then add #Shorts  (recommended)
2. What shape does torch.dot return? The 0-D tensor explained #Shorts
3. torch.dot only takes 1-D tensors: use @ for matrices #Shorts

## Description

```
How torch.dot works: it multiplies two equal-length vectors pair by pair and adds the products, so [1, 2, 3] dot [4, 5, 6] is 4 + 10 + 18 = 32. The shared axis is summed away, giving a 0-D tensor of shape (). torch.dot only accepts 1-D tensors; use @ for matrices.

Quiz: a and b are (3,). What shape is torch.dot(a, b)?
A) (3,)  B) (3, 3)  C) (), a scalar  D) (1,)
(answer in the video)

Gotcha: torch.dot is 1-D only. torch.dot(A, b) → error: 1D tensors expected; A @ B → matrix product.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/linear-algebra/dot?tab=animate

torch.dot(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.dot, pytorch, dot product, 0-D tensor, scalar, matmul, @ operator, linear algebra, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: a and b are (3,). What shape is torch.dot(a, b)? A) (3,)  B) (3, 3)  C) (), a scalar  D) (1,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/dot.jpg
- Video: frontend/public/reels/torch/dot.mp4
