# PyTorch: transpose

## Title (pick one; first = recommended)

1. torch.transpose in 60 seconds: rows become columns #Shorts  (recommended)
2. transpose visualized: x[i, j] moves to out[j, i] #Shorts
3. Why .view() fails after transpose #Shorts

## Description

```
How torch.transpose works: the two chosen dimensions swap, so x[i, j] moves to out[j, i] and a (2, 3) tensor becomes (3, 2). Nothing is computed; the result is a view that shares memory with x and is not contiguous.

Quiz: x = [[0, 1, 2], [3, 4, 5]]. What is the first row of x.T?
A) [0, 1]  B) [0, 3]  C) [0, 1, 2]
(answer in the video)

Gotcha: .view fails after transpose. x.T.view(6) → RuntimeError: not contiguous; x.T.reshape(6) → works (copies).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/transpose?tab=animate

torch.transpose(x, 0, 1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.transpose, transpose, .T, contiguous, view vs reshape, tensor shapes, strides, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x = [[0, 1, 2], [3, 4, 5]]. What is the first row of x.T? A) [0, 1]  B) [0, 3]  C) [0, 1, 2] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/transpose.jpg
- Video: frontend/public/reels/torch/transpose.mp4
