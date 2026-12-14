# PyTorch: gt

## Title (pick one; first = recommended)

1. torch.gt in 60 seconds: is 3 › 3 True or False? #Shorts  (recommended)
2. Boolean masks visualized: x › 0 in PyTorch #Shorts
3. torch.gt explained: strict comparison and bool dtype #Shorts

## Description

```
How torch.gt works: every element is compared with the threshold and the result is a boolean mask of the same shape. The comparison is strict, so the threshold itself gives False; call .float() on the mask before averaging it.

Quiz: What is torch.tensor([3.]) › 3?
A) tensor([True])  B) tensor([False])  C) tensor([1.])  D) an error
(answer in the video)

Gotcha: Convert the mask before averaging. (x › 0).mean() → error: bool has no mean; (x › 0).float().mean() → tensor(0.5000).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/gt?tab=animate

torch.gt(x, 0.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.gt, greater than, boolean mask, comparison, bool dtype, pytorch, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.tensor([3.]) › 3? A) tensor([True])  B) tensor([False])  C) tensor([1.])  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/gt.jpg
- Video: frontend/public/reels/torch/gt.mp4
