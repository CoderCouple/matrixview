# PyTorch: narrow

## Title (pick one; first = recommended)

1. torch.narrow in 60 seconds: length, not end index #Shorts  (recommended)
2. torch.narrow visualized: slice a tensor without copying #Shorts
3. Which slice is torch.narrow(x, 1, 2, 3)? #Shorts

## Description

```
How torch.narrow works: along one dim it keeps length consecutive positions starting at start, so torch.narrow(x, 1, 1, 3) is x[:, 1:4]. Only that dim changes, so a (4, 5) tensor becomes (4, 3), start + length must fit inside the dim, and the result is a view that shares memory with x.

Quiz: Which slice is the same as torch.narrow(x, 1, 2, 3)?
A) x[:, 2:3]  B) x[:, 2:5]  C) x[2:5, :]  D) x[:, 3:5]
(answer in the video)

Gotcha: start + length must fit. torch.narrow(x, 1, 3, 3) → error: 3 + 3 exceeds size 5; torch.narrow(x, 1, 3, 2) → last two columns, shape (4, 2).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/narrow?tab=animate

torch.narrow(x, 1, 1, 3)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.narrow, narrow, pytorch slicing, tensor view, tensor shapes, dim, pytorch indexing, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Which slice is the same as torch.narrow(x, 1, 2, 3)? A) x[:, 2:3]  B) x[:, 2:5]  C) x[2:5, :]  D) x[:, 3:5] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/narrow.jpg
- Video: frontend/public/reels/torch/narrow.mp4
