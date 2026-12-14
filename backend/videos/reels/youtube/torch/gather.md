# PyTorch: gather

## Title (pick one; first = recommended)

1. torch.gather in 60 seconds: each row picks its own columns #Shorts  (recommended)
2. torch.gather visualized: why the output has index's shape #Shorts
3. torch.gather RuntimeError? Your index needs unsqueeze #Shorts

## Description

```
How torch.gather works: along dim=1, each row of index lists which columns to read from the same row of x, so out[i][j] = x[i][index[i][j]]. The output always takes index's shape, and index must have as many dims as x, so a (N,) index needs unsqueeze(1).

Quiz: x is (4, 10), index is (4, 3). What shape is torch.gather(x, 1, index)?
A) (4, 10)  B) (4, 3)  C) (3, 10)  D) (12,)
(answer in the video)

Gotcha: index needs the same number of dims. x.gather(1, idx) → idx (3,): RuntimeError; x.gather(1, idx.unsqueeze(1)) → idx (3, 1): out (3, 1).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/gather?tab=animate

torch.gather(x, 1, index)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.gather, gather, pytorch, indexing, index tensor, unsqueeze, cross entropy, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (4, 10), index is (4, 3). What shape is torch.gather(x, 1, index)? A) (4, 10)  B) (4, 3)  C) (3, 10)  D) (12,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/gather.jpg
- Video: frontend/public/reels/torch/gather.mp4
