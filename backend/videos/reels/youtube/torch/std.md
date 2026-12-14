# PyTorch: std

## Title (pick one; first = recommended)

1. torch.std in 60 seconds: why it divides by n - 1 #Shorts  (recommended)
2. Standard deviation, visualized step by step with torch.std #Shorts
3. torch.std vs population std: correction=0 explained #Shorts

## Description

```
How torch.std works: for each row it finds the mean, squares every distance from it, adds the squares, divides by n - 1 and takes the square root, so [[2, 4, 6], [1, 4, 7]] with dim=1 gives [2, 3]. The reduced dim disappears: (2, 3) becomes (2,). Pass correction=0 to divide by n instead.

Quiz: By default, torch.std divides the squared distances by…
A) n  B) n − 1  C) n + 1  D) √n
(answer in the video)

Gotcha: Divide by n? Pass correction=0. x.std(dim=1) → [2, 3]: divides by n - 1; x.std(dim=1, correction=0) → [1.63, 2.45]: divides by n.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/std?tab=animate

torch.std(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.std, standard deviation, pytorch, Bessel's correction, unbiased, correction=0, variance, tensor shapes, statistics, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: By default, torch.std divides the squared distances by… A) n  B) n − 1  C) n + 1  D) √n Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/std.jpg
- Video: frontend/public/reels/torch/std.mp4
