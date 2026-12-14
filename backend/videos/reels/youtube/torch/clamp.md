# PyTorch: clamp

## Title (pick one; first = recommended)

1. torch.clamp in 60 seconds: a floor and a ceiling for every value #Shorts  (recommended)
2. torch.clamp visualized: why clamp(x, min=0) is relu #Shorts
3. What does 5 become in clamp(x, -1, 2)? #Shorts

## Description

```
How torch.clamp works: values below min are raised to min, values above max are lowered to max, and everything in between passes through. The shape never changes, (2, 4) stays (2, 4), but clipped values get zero gradient.

Quiz: torch.clamp(x, min=-1, max=2). What does 5 become?
A) -1  B) 2  C) 5  D) 0
(answer in the video)

Gotcha: Clipped values get zero gradient. x.clamp(-1, 2) → grad of clipped values: 0; x.clamp(min=0) → same as torch.relu(x).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/clamp?tab=animate

torch.clamp(x, min=-1.0, max=2.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.clamp, clamp, clip, relu, gradient, pytorch, tensor shapes, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: torch.clamp(x, min=-1, max=2). What does 5 become? A) -1  B) 2  C) 5  D) 0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/clamp.jpg
- Video: frontend/public/reels/torch/clamp.mp4
