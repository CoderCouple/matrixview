# PyTorch: div

## Title (pick one; first = recommended)

1. torch.div in 60 seconds: why 7 / 2 is 3.5, not 3 #Shorts  (recommended)
2. Tensor division with broadcasting, visualized #Shorts
3. Divide by zero in PyTorch? No error, just inf and nan #Shorts

## Description

```
How torch.div works: matching cells are divided element by element, with broadcasting, so a (2, 3) matrix divided by a (3,) vector divides each column by its own number. Slash is true division and always returns floats, and dividing by zero silently gives inf or nan.

Quiz: What is torch.tensor([7]) / torch.tensor([2])?
A) tensor([3])  B) tensor([3.5000])  C) tensor([4])  D) an error
(answer in the video)

Gotcha: Divide by zero? No error. x / 0 → inf, or nan for 0 / 0; x / (y + 1e-8) → safe with an epsilon.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/div?tab=animate

torch.div(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.div, division, true division, floor division, broadcasting, divide by zero, inf nan, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.tensor([7]) / torch.tensor([2])? A) tensor([3])  B) tensor([3.5000])  C) tensor([4])  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/div.jpg
- Video: frontend/public/reels/torch/div.mp4
