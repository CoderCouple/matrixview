# PyTorch: full

## Title (pick one; first = recommended)

1. torch.full in 60 seconds: why full((2, 2), 7) is int64 #Shorts  (recommended)
2. torch.full visualized: one value in every cell #Shorts
3. torch.full dtype trap: 7 vs 7. #Shorts

## Description

```
How torch.full works: it builds a new tensor of the size you pass and puts the same fill value in every cell, so torch.full((2, 3), 7.) is a (2, 3) grid of sevens. The dtype follows the fill value: 7. gives float32, but a plain 7 gives int64.

Quiz: What is the dtype of torch.full((2, 2), 7)?
A) torch.float32  B) torch.int64  C) torch.float64  D) torch.int32
(answer in the video)

Gotcha: The dtype follows the fill value. torch.full((2, 2), 7) → int64, not float; torch.full((2, 2), 7.) → float32.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/full?tab=animate

torch.full((2, 3), 7.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.full, pytorch full, tensor creation, dtype, int64, float32, tensor shapes, torch.ones, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is the dtype of torch.full((2, 2), 7)? A) torch.float32  B) torch.int64  C) torch.float64  D) torch.int32 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/full.jpg
- Video: frontend/public/reels/torch/full.mp4
