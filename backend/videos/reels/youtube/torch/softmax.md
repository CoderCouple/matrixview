# PyTorch: softmax

## Title (pick one; first = recommended)

1. F.softmax in 60 seconds: scores to probabilities, visualized #Shorts  (recommended)
2. Softmax step by step: exponentiate, sum, divide #Shorts
3. Don't softmax before CrossEntropyLoss! PyTorch softmax explained #Shorts

## Description

```
How F.softmax works: each row is exponentiated, summed and divided by its total, so every row becomes positive probabilities that sum to 1. The shape never changes; dim only picks which slices are normalised. CrossEntropyLoss expects raw logits, so don't apply softmax first.

Quiz: What shape is F.softmax(torch.zeros(3, 5), dim=0)?
A) (3, 5)  B) (1, 5)  C) (3, 1)  D) (5,)
(answer in the video)

Gotcha: CrossEntropyLoss wants raw logits. loss_fn(F.softmax(z, 1), y) → softmax applied twice; loss_fn(z, y) → raw logits.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/activation/softmax?tab=animate

F.softmax(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.softmax, F.softmax, softmax, probabilities, logits, CrossEntropyLoss, dim, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What shape is F.softmax(torch.zeros(3, 5), dim=0)? A) (3, 5)  B) (1, 5)  C) (3, 1)  D) (5,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/softmax.jpg
- Video: frontend/public/reels/torch/softmax.mp4
