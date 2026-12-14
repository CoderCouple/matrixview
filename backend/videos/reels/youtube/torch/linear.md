# PyTorch: linear

## Title (pick one; first = recommended)

1. nn.Linear in 60 seconds: why the weight is (out, in) #Shorts  (recommended)
2. F.linear visualized: x @ weight.T + bias #Shorts
3. nn.Linear(3, 4) weight shape? It's (4, 3) #Shorts

## Description

```
How a linear layer works: each output feature is a row of the weight dotted with a row of x, plus that feature's bias. The weight is stored as (out, in), so F.linear computes x @ weight.T + bias, and (2, 3) with a (2, 3) weight gives (2, 2).

Quiz: nn.Linear(3, 4) stores a weight of which shape?
A) (3, 4)  B) (4, 3)  C) (4,)  D) (3,)
(answer in the video)

Gotcha: weight is (out, in). x @ weight + bias → (2, 3) @ (2, 3): error; x @ weight.T + bias → same as F.linear: (2, 2).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/linear?tab=animate

F.linear(x, weight, bias)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
F.linear, nn.Linear, linear layer, fully connected, weight transpose, bias, pytorch, tensor shapes, neural networks, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: nn.Linear(3, 4) stores a weight of which shape? A) (3, 4)  B) (4, 3)  C) (4,)  D) (3,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/linear.jpg
- Video: frontend/public/reels/torch/linear.mp4
