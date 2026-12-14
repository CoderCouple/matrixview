# PyTorch: linspace

## Title (pick one; first = recommended)

1. torch.linspace in 60 seconds: steps counts points, not gaps #Shorts  (recommended)
2. torch.linspace(0, 1, 5): why the gap is 0.25, not 0.2 #Shorts
3. linspace vs arange: both ends included, visualized #Shorts

## Description

```
How torch.linspace works: it returns exactly steps evenly spaced values from start to end, both ends included. With 5 points there are only 4 gaps, so torch.linspace(0, 2, 5) is [0, 0.5, 1, 1.5, 2] with shape (5,).

Quiz: What is the gap between points in torch.linspace(0, 1, 5)?
A) 0.2  B) 0.25  C) 0.5  D) 5
(answer in the video)

Gotcha: steps counts points, not gaps. torch.linspace(0, 10, 10) → 0, 1.11, 2.22, ..., 10; torch.linspace(0, 10, 11) → 0, 1, 2, ..., 10.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/linspace?tab=animate

torch.linspace(0.0, 2.0, 5)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.linspace, linspace, pytorch, evenly spaced, arange vs linspace, tensor creation, tensor shapes, off by one, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is the gap between points in torch.linspace(0, 1, 5)? A) 0.2  B) 0.25  C) 0.5  D) 5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/linspace.jpg
- Video: frontend/public/reels/torch/linspace.mp4
