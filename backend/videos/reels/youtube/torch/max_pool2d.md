# PyTorch: max_pool2d

## Title (pick one; first = recommended)

1. max_pool2d in 60 seconds: why 4x4 becomes 2x2 #Shorts  (recommended)
2. Max pooling visualized: each window keeps its max #Shorts
3. F.max_pool2d stride explained: 2x2 vs 3x3 output #Shorts

## Description

```
How F.max_pool2d works: a window slides over each 2-D map and keeps only the largest value in each window. With a 2x2 kernel and stride 2, a (1, 1, 4, 4) map becomes (1, 1, 2, 2); batch and channels pass through. Stride defaults to the kernel size, and stride 1 gives overlapping windows and a (1, 1, 3, 3) result.

Quiz: x is (1, 1, 4, 4). What shape is F.max_pool2d(x, 2, 2)?
A) (1, 1, 3, 3)  B) (1, 1, 2, 2)  C) (1, 1, 4, 4)  D) (2, 2)
(answer in the video)

Gotcha: Stride defaults to the kernel size. F.max_pool2d(x, 2) → stride 2: (1, 1, 2, 2); F.max_pool2d(x, 2, 1) → overlapping: (1, 1, 3, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/max_pool2d?tab=animate

F.max_pool2d(x, 2, 2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
max_pool2d, max pooling, torch.nn.functional, CNN, pooling layer, stride, kernel size, tensor shapes, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (1, 1, 4, 4). What shape is F.max_pool2d(x, 2, 2)? A) (1, 1, 3, 3)  B) (1, 1, 2, 2)  C) (1, 1, 4, 4)  D) (2, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/max_pool2d.jpg
- Video: frontend/public/reels/torch/max_pool2d.mp4
