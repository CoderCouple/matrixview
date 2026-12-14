# PyTorch: mean

## Title (pick one; first = recommended)

1. torch.mean in 60 seconds: what does dim=1 average? #Shorts  (recommended)
2. x.mean(dim=1) visualized: add each row, divide by n #Shorts
3. Why torch.arange(6).mean() fails: mean needs floats #Shorts

## Description

```
How torch.mean works along a dimension: with dim=1 each row of a (2, 3) tensor is added up and divided by 3, the size of that dimension, so [[1, 2, 6], [3, 5, 7]] gives [3., 5.]. The averaged dimension disappears unless you pass keepdim=True, and mean only works on floating-point tensors.

Quiz: What is x.mean(dim=1) for x = [[1, 2, 6], [3, 5, 7]]?
A) [3., 5.]  B) [2., 3.5, 6.5]  C) [[3.], [5.]]  D) 4.
(answer in the video)

Gotcha: mean needs a float tensor. torch.arange(6).mean() → error: int64 has no mean; torch.arange(6.).mean() → tensor(2.5000).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/mean?tab=animate

torch.mean(x, dim=1, keepdim=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.mean, mean, average, dim, keepdim, reduction, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is x.mean(dim=1) for x = [[1, 2, 6], [3, 5, 7]]? A) [3., 5.]  B) [2., 3.5, 6.5]  C) [[3.], [5.]]  D) 4. Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/mean.jpg
- Video: frontend/public/reels/torch/mean.mp4
