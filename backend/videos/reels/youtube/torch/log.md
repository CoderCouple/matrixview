# PyTorch: log

## Title (pick one; first = recommended)

1. torch.log in 60 seconds: when is the log negative? #Shorts  (recommended)
2. torch.log visualized: the natural log, element by element #Shorts
3. torch.log(0) is -inf! The epsilon trick explained #Shorts

## Description

```
How torch.log works: it applies the natural logarithm to every element, crossing zero at x = 1, going negative for 0 ‹ x ‹ 1 and growing ever slower above 1. The shape never changes, so a (2, 4) tensor gives a (2, 4) result. log(0) is -inf and log of a negative number is nan, so add a small epsilon inside the log.

Quiz: For which inputs is torch.log(x) negative?
A) x ‹ 0  B) 0 ‹ x ‹ 1  C) x › 1  D) never
(answer in the video)

Gotcha: log(0) is -inf. torch.log(p) → -inf where p == 0; torch.log(p + 1e-8) → finite everywhere.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/log?tab=animate

torch.log(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.log, pytorch log, natural logarithm, elementwise, log(0) -inf, nan, epsilon, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: For which inputs is torch.log(x) negative? A) x ‹ 0  B) 0 ‹ x ‹ 1  C) x › 1  D) never Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/log.jpg
- Video: frontend/public/reels/torch/log.mp4
