# PyTorch: masked_fill

## Title (pick one; first = recommended)

1. masked_fill in 60 seconds: overwrite where the mask is True #Shorts  (recommended)
2. PyTorch masked_fill visualized: True replaces, False keeps #Shorts
3. Why your integer mask breaks masked_fill #Shorts

## Description

```
How Tensor.masked_fill works: wherever the boolean mask is True the element is overwritten with the fill value, and wherever it is False x is kept. The shape never changes, so a (2, 3) tensor stays (2, 3); the mask only has to broadcast to x's shape and must be boolean.

Quiz: Where mask is True, what does masked_fill do?
A) The element is kept  B) It's replaced with -1  C) It's removed from x
(answer in the video)

Gotcha: The mask must be boolean. x.masked_fill(mask.int(), -1) → RuntimeError: needs a bool mask; x.masked_fill(mask, -1) → bool mask, shape (2, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/masked_fill?tab=animate

x.masked_fill(mask, -1.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
masked_fill, torch masked_fill, pytorch, boolean mask, attention mask, broadcasting, tensor shapes, torch.where, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Where mask is True, what does masked_fill do? A) The element is kept  B) It's replaced with -1  C) It's removed from x Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/masked_fill.jpg
- Video: frontend/public/reels/torch/masked_fill.mp4
