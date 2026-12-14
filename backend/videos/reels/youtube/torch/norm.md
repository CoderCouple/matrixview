# PyTorch: norm

## Title (pick one; first = recommended)

1. torch.linalg.vector_norm in 60 seconds: the length of every row #Shorts  (recommended)
2. PyTorch norm visualized: square, sum, square root #Shorts
3. Normalising rows in PyTorch? Don't forget keepdim=True #Shorts

## Description

```
How torch.linalg.vector_norm works: square every entry, add them up and take the square root. With dim=1 each row of a (2, 3) tensor is one vector, so [[3, 4, 0], [1, 2, 2]] gives lengths [5, 3] and shape (2,). To normalise rows, divide by x.norm(dim=1, keepdim=True) so the (2, 1) result broadcasts.

Quiz: x is (2, 3). What shape is torch.linalg.vector_norm(x, dim=1)?
A) (3,)  B) (2,)  C) (2, 1)  D) ()
(answer in the video)

Gotcha: Normalise rows with keepdim=True. x / x.norm(dim=1) → (2,) vs (2, 3): size error; x / x.norm(dim=1, keepdim=True) → (2, 1) broadcasts: unit rows.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/norm?tab=animate

torch.linalg.vector_norm(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.linalg.vector_norm, torch.norm, pytorch norm, L2 norm, Euclidean norm, vector length, normalize, keepdim, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3). What shape is torch.linalg.vector_norm(x, dim=1)? A) (3,)  B) (2,)  C) (2, 1)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/norm.jpg
- Video: frontend/public/reels/torch/norm.mp4
