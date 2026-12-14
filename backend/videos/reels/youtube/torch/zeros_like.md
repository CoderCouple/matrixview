# PyTorch: zeros_like

## Title (pick one; first = recommended)

1. torch.zeros_like in 60 seconds: it copies more than the shape #Shorts  (recommended)
2. zeros_like vs zeros: why your zeros are int64 #Shorts
3. What dtype does torch.zeros_like give? #Shorts

## Description

```
How torch.zeros_like works: it reads only x's shape, dtype and device and ignores its values, so a (2, 3) int64 tensor gives (2, 3) int64 zeros. Writing 0.7 into those zeros stores 0; pass dtype=torch.float32 when you need floats.

Quiz: x = torch.arange(6) (int64). What is the dtype of torch.zeros_like(x)?
A) torch.float32  B) torch.int64  C) torch.float64  D) torch.bool
(answer in the video)

Gotcha: Integer in, integer zeros out. z[0, 0] = 0.7 → z is int64: stores 0; z = z.float() → float32 zeros: 0.7 sticks.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/zeros_like?tab=animate

torch.zeros_like(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.zeros_like, zeros_like, torch.zeros, dtype, tensor creation, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x = torch.arange(6) (int64). What is the dtype of torch.zeros_like(x)? A) torch.float32  B) torch.int64  C) torch.float64  D) torch.bool Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/zeros_like.jpg
- Video: frontend/public/reels/torch/zeros_like.mp4
