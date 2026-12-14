# PyTorch: pow

## Title (pick one; first = recommended)

1. torch.pow in 60 seconds: why (-4) ** 0.5 is nan #Shorts  (recommended)
2. Squaring a tensor, visualized: torch.pow and the parabola #Shorts
3. torch.pow explained: elementwise powers, same shape #Shorts

## Description

```
How torch.pow works: every element is raised to the same exponent on its own, so a (2, 3) tensor stays (2, 3). Squaring wipes out the sign, and a negative base with a fractional exponent quietly gives nan instead of an error.

Quiz: What is torch.tensor([-4.]) ** 0.5?
A) 2  B) -2  C) nan  D) an error
(answer in the video)

Gotcha: Negative base, half power: nan. torch.tensor([4.]) ** 0.5 → tensor([2.]); torch.tensor([-4.]) ** 0.5 → tensor([nan]), no error.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/pow?tab=animate

torch.pow(x, 2.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.pow, pow, power, elementwise, square, nan, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.tensor([-4.]) ** 0.5? A) 2  B) -2  C) nan  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/pow.jpg
- Video: frontend/public/reels/torch/pow.mp4
