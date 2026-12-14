# PyTorch: abs

## Title (pick one; first = recommended)

1. torch.abs in 60 seconds: negatives flip, positives stay #Shorts  (recommended)
2. torch.abs visualized: the V-shaped function #Shorts
3. The int8 trap: torch.abs(-128) is still -128 #Shorts

## Description

```
How torch.abs works: every element is replaced by its distance from zero, so negatives flip to positive and everything else is unchanged. It is elementwise, so a (2, 4) tensor gives a (2, 4) result. Watch out for int8: abs(-128) overflows and stays -128.

Quiz: What is torch.abs(torch.tensor([-2.5, 2.5]))?
A) [-2.5, 2.5]  B) [2.5, 2.5]  C) [2.5, -2.5]  D) [0, 5]
(answer in the video)

Gotcha: int8 overflow: −128 stays −128. x.abs() → float -128 gives 128; x.to(torch.int8).abs() → int8 -128 gives -128.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/abs?tab=animate

torch.abs(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.abs, abs, absolute value, elementwise, int8 overflow, L1 loss, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.abs(torch.tensor([-2.5, 2.5]))? A) [-2.5, 2.5]  B) [2.5, 2.5]  C) [2.5, -2.5]  D) [0, 5] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/abs.jpg
- Video: frontend/public/reels/torch/abs.mp4
