# PyTorch: sqrt

## Title (pick one; first = recommended)

1. torch.sqrt in 60 seconds: why sqrt(-9) is nan #Shorts  (recommended)
2. Square roots of a tensor, visualized: torch.sqrt #Shorts
3. torch.sqrt explained: elementwise roots, same shape #Shorts

## Description

```
How torch.sqrt works: every element goes through the square-root curve on its own, so a (2, 3) tensor of 0, 1, 4, 9, 16, 25 becomes 0, 1, 2, 3, 4, 5 and stays (2, 3). A negative input has no real root, and torch quietly returns nan instead of raising an error.

Quiz: What is torch.sqrt(torch.tensor([-9.]))?
A) -3  B) 3  C) nan  D) an error
(answer in the video)

Gotcha: Negative input: nan, no error. torch.sqrt(torch.tensor([9.])) → tensor([3.]); torch.sqrt(torch.tensor([-9.])) → tensor([nan]), no error.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/sqrt?tab=animate

torch.sqrt(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.sqrt, sqrt, square root, elementwise, nan, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.sqrt(torch.tensor([-9.]))? A) -3  B) 3  C) nan  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/sqrt.jpg
- Video: frontend/public/reels/torch/sqrt.mp4
