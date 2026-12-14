# PyTorch: max

## Title (pick one; first = recommended)

1. torch.max with dim returns TWO tensors: values and indices #Shorts  (recommended)
2. torch.max in 60 seconds: a knock-out along each row #Shorts
3. Why torch.max(x, dim=1) + 1 fails #Shorts

## Description

```
How torch.max works with a dim: each row runs a knock-out and returns both the winning values and their indices. A (2, 4) tensor with dim=1 gives values of shape (2,) and int64 indices of shape (2,). Because the result is a pair, unpack it or use .values.

Quiz: What does torch.max(x, dim=1) return?
A) just the max values  B) a pair: values and indices  C) one flat index
(answer in the video)

Gotcha: With a dim, it's a pair. torch.max(x, dim=1) + 1 → TypeError: it's a tuple; torch.max(x, dim=1).values + 1 → tensor([8., 9.]).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/max?tab=animate

torch.max(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.max, max, argmax, values and indices, reduction, pytorch, tensor shapes, keepdim, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.max(x, dim=1) return? A) just the max values  B) a pair: values and indices  C) one flat index Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/max.jpg
- Video: frontend/public/reels/torch/max.mp4
