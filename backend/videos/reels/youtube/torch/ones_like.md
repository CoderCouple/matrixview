# PyTorch: ones_like

## Title (pick one; first = recommended)

1. torch.ones_like in 60 seconds: same shape, same dtype, all ones #Shorts  (recommended)
2. torch.ones_like keeps the dtype: int in, int ones out #Shorts
3. What does torch.ones_like(torch.arange(4)) print? #Shorts

## Description

```
How torch.ones_like works: it reads only the shape, dtype and device of x and ignores its values, so every output cell is 1. A (2, 3) input gives a (2, 3) output, and an int64 input gives int64 ones like tensor([1, 1, 1, 1]).

Quiz: x = torch.arange(4) (int64). What does torch.ones_like(x) print?
A) tensor([1., 1., 1., 1.])  B) tensor([1, 1, 1, 1])  C) tensor([0, 1, 2, 3])
(answer in the video)

Gotcha: It keeps the dtype of x. out[0] = 0.5 → stores 0: out is int64; out = out.float() → converts to float32.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/ones_like?tab=animate

torch.ones_like(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.ones_like, ones_like, pytorch, tensor creation, dtype, tensor shapes, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x = torch.arange(4) (int64). What does torch.ones_like(x) print? A) tensor([1., 1., 1., 1.])  B) tensor([1, 1, 1, 1])  C) tensor([0, 1, 2, 3]) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/ones_like.jpg
- Video: frontend/public/reels/torch/ones_like.mp4
