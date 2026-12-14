# PyTorch: stack

## Title (pick one; first = recommended)

1. torch.stack in 60 seconds: where does the new axis go? #Shorts  (recommended)
2. torch.stack vs torch.cat: a new dim, not a longer one #Shorts
3. Why torch.stack(dim=2) gives (2, 3, 2) #Shorts

## Description

```
How torch.stack works: it piles same-shaped tensors along a brand new dimension, so out[0] is a and out[1] is b. The new axis has one slot per tensor and sits at position dim: two (2, 3) tensors give (2, 2, 3) with dim=0 and (2, 3, 2) with dim=2.

Quiz: a and b are (2, 3). Shape of torch.stack([a, b], dim=2)?
A) (4, 3)  B) (2, 2, 3)  C) (2, 3, 2)  D) (2, 6)
(answer in the video)

Gotcha: Shapes must match exactly. torch.stack([a, b]) → (2, 3) and (2, 3): fine; torch.stack([a, torch.ones(3, 3)]) → RuntimeError: sizes differ.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/stack?tab=animate

torch.stack([a, b], dim=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.stack, pytorch stack, torch.cat, new dimension, tensor shapes, batching, pytorch, dim argument, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: a and b are (2, 3). Shape of torch.stack([a, b], dim=2)? A) (4, 3)  B) (2, 2, 3)  C) (2, 3, 2)  D) (2, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/stack.jpg
- Video: frontend/public/reels/torch/stack.mp4
