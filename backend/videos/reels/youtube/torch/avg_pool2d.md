# PyTorch: avg_pool2d

## Title (pick one; first = recommended)

1. avg_pool2d in 60 seconds: why 4x4 becomes 2x2 #Shorts  (recommended)
2. Average pooling visualized: every window becomes its mean #Shorts
3. F.avg_pool2d stride defaults to the kernel size! #Shorts

## Description

```
How F.avg_pool2d works: a 2x2 window slides over each map and is replaced by its average, so the top-left window 0, 1, 4, 5 gives 2.5. Batch and channels pass through and each side becomes (H - k) / s + 1, so (1, 1, 4, 4) with kernel 2, stride 2 gives (1, 1, 2, 2).

Quiz: x is (1, 1, 4, 4). What shape is F.avg_pool2d(x, 2, 2)?
A) (1, 1, 2, 2)  B) (1, 1, 3, 3)  C) (1, 1, 4, 4)  D) (1, 1, 8, 8)
(answer in the video)

Gotcha: Stride defaults to the kernel size. F.avg_pool2d(x, 2) → stride=2: (1, 1, 2, 2); F.avg_pool2d(x, 2, stride=1) → overlapping: (1, 1, 3, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/avg_pool2d?tab=animate

F.avg_pool2d(x, 2, 2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
avg_pool2d, average pooling, torch.nn.functional, pooling, CNN, stride, kernel size, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (1, 1, 4, 4). What shape is F.avg_pool2d(x, 2, 2)? A) (1, 1, 2, 2)  B) (1, 1, 3, 3)  C) (1, 1, 4, 4)  D) (1, 1, 8, 8) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/avg_pool2d.jpg
- Video: frontend/public/reels/torch/avg_pool2d.mp4
