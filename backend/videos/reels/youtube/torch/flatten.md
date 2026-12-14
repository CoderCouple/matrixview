# PyTorch: flatten

## Title (pick one; first = recommended)

1. torch.flatten in 60 seconds: any shape into one line #Shorts  (recommended)
2. torch.flatten forgot start_dim=1? Your batch is gone #Shorts
3. What shape does torch.flatten give for (32, 3, 8, 8)? #Shorts

## Description

```
How torch.flatten works: it reads the tensor in row-major order and lays every element out in one line, so (2, 3, 2) becomes (12,). By default start_dim=0 merges the batch axis too; pass start_dim=1 to keep one row per sample, e.g. (32, 3, 8, 8) → (32, 192).

Quiz: x is (32, 3, 8, 8). What is torch.flatten(x).shape?
A) (32, 192)  B) (6144,)  C) (32, 3, 64)
(answer in the video)

Gotcha: Keep the batch: start_dim=1. x.flatten() → (32, 3, 8, 8) → (6144,); x.flatten(start_dim=1) → (32, 192): one row each.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/flatten?tab=animate

torch.flatten(x, start_dim=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.flatten, flatten, pytorch, start_dim, row-major order, reshape, tensor shapes, CNN features, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (32, 3, 8, 8). What is torch.flatten(x).shape? A) (32, 192)  B) (6144,)  C) (32, 3, 64) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/flatten.jpg
- Video: frontend/public/reels/torch/flatten.mp4
