# PyTorch: tanh

## Title (pick one; first = recommended)

1. torch.tanh in 60 seconds: every value squashed into (−1, 1) #Shorts  (recommended)
2. tanh vs sigmoid: why tanh(0) is 0, not 0.5 #Shorts
3. torch.tanh visualized: the S curve, element by element #Shorts

## Description

```
How torch.tanh works: every element goes through the S-shaped hyperbolic tangent curve on its own, so a (2, 3) tensor stays (2, 3). Outputs lie in (−1, 1) and are centred on 0, unlike sigmoid's (0, 1); in fact tanh(x) = 2·sigmoid(2x) − 1.

Quiz: torch.tanh(x) squashes values into which range?
A) (0, 1)  B) (−1, 1)  C) (0, ∞)  D) No limit
(answer in the video)

Gotcha: tanh is not sigmoid. torch.sigmoid(torch.tensor(0.)) → tensor(0.5000); torch.tanh(torch.tensor(0.)) → tensor(0.).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/activation/tanh?tab=animate

torch.tanh(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.tanh, tanh, hyperbolic tangent, activation function, sigmoid, elementwise, tensor shapes, pytorch, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: torch.tanh(x) squashes values into which range? A) (0, 1)  B) (−1, 1)  C) (0, ∞)  D) No limit Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/tanh.jpg
- Video: frontend/public/reels/torch/tanh.mp4
