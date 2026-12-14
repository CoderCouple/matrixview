# PyTorch: repeat

## Title (pick one; first = recommended)

1. torch repeat in 60 seconds: (2, 2).repeat(2, 3) = (4, 6) #Shorts  (recommended)
2. x.repeat vs repeat_interleave: [1, 2, 1, 2] or [1, 1, 2, 2]? #Shorts
3. PyTorch repeat takes counts, not a shape #Shorts

## Description

```
How tensor.repeat works in PyTorch: it tiles the whole tensor, making real copies in new memory. Each size is multiplied by its count, so a (2, 2) tensor repeated (2, 3) becomes (4, 6). It takes counts per axis, not the target shape like expand.

Quiz: What is x.repeat(2) for x = torch.tensor([1, 2])?
A) [1, 1, 2, 2]  B) [1, 2, 1, 2]  C) [[1, 2], [1, 2]]  D) [2, 4]
(answer in the video)

Gotcha: Counts, not the final shape. col.repeat(3, 4) → (3, 1) → (9, 4); col.repeat(1, 4) → (3, 1) → (3, 4).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/repeat?tab=animate

x.repeat(*(2, 3))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.repeat, tensor.repeat, pytorch repeat, repeat_interleave, expand, tiling, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is x.repeat(2) for x = torch.tensor([1, 2])? A) [1, 1, 2, 2]  B) [1, 2, 1, 2]  C) [[1, 2], [1, 2]]  D) [2, 4] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/repeat.jpg
- Video: frontend/public/reels/torch/repeat.mp4
