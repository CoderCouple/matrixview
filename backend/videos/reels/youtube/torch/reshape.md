# PyTorch: reshape

## Title (pick one; first = recommended)

1. torch.reshape in 60 seconds: reshape is NOT transpose #Shorts  (recommended)
2. reshape vs transpose: same shape, different order #Shorts
3. How torch.reshape re-reads the same numbers #Shorts

## Description

```
How torch.reshape works: it reads the elements in row-major order and writes them into the new shape, with no arithmetic. A (2, 3) reshaped to (3, 2) keeps the order 0..5, which is different from transposing it.

Quiz: x is (2, 3). How do x.reshape(3, 2) and x.T compare?
A) They are identical  B) Same shape, different order  C) Different shapes
(answer in the video)

Gotcha: reshape keeps order, .T swaps. x.reshape(3, 2) → [[0, 1], [2, 3], [4, 5]]: same order; x.T → [[0, 3], [1, 4], [2, 5]]: rows and columns swap.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/reshape?tab=animate

torch.reshape(x, (3, 2))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.reshape, reshape, view, row-major order, transpose, tensor shapes, -1 in reshape, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3). How do x.reshape(3, 2) and x.T compare? A) They are identical  B) Same shape, different order  C) Different shapes Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/reshape.jpg
- Video: frontend/public/reels/torch/reshape.mp4
