# PyTorch: expand

## Title (pick one; first = recommended)

1. torch expand in 60 seconds: (3, 1) to (3, 4) with zero copies #Shorts  (recommended)
2. PyTorch expand vs repeat: view or copy? #Shorts
3. Why does expand(3, 4) fail on a (3, 2) tensor? #Shorts

## Description

```
How Tensor.expand works: every size-1 axis stretches to the target size by reusing the same memory with stride 0, so a (3, 1) column becomes a (3, 4) view with nothing copied. Only size-1 axes can grow; use repeat when you need real copies.

Quiz: Which call fails?
A) zeros(3, 1).expand(3, 5)  B) zeros(1, 5).expand(4, 5)  C) zeros(3, 2).expand(3, 4)
(answer in the video)

Gotcha: Only size-1 axes can expand. zeros(3, 2).expand(3, 4) → RuntimeError: size 2 can't grow; zeros(3, 2).repeat(1, 2) → a real (3, 4) copy.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/expand?tab=animate

x.expand(*(3, 4))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.expand, pytorch expand, expand vs repeat, broadcasting, stride, tensor view, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Which call fails? A) zeros(3, 1).expand(3, 5)  B) zeros(1, 5).expand(4, 5)  C) zeros(3, 2).expand(3, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/expand.jpg
- Video: frontend/public/reels/torch/expand.mp4
