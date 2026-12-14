# PyTorch: topk

## Title (pick one; first = recommended)

1. torch.topk in 60 seconds: the k largest values and where they were #Shorts  (recommended)
2. torch.topk visualized: values AND indices #Shorts
3. What does torch.topk return? Two tensors, not one #Shorts

## Description

```
How torch.topk works: along dim it picks the k largest values, largest first, and returns them together with their original indices. The chosen dim shrinks to k, so a (2, 4) tensor with k=2, dim=1 gives values and indices of shape (2, 2).

Quiz: x is (2, 4). What does torch.topk(x, 2, dim=1) return?
A) one (2,) tensor  B) one (2, 2) tensor  C) two (2, 2) tensors
(answer in the video)

Gotcha: It returns a pair: unpack it. x.topk(5, dim=1) → error: k › 4; v, i = x.topk(2, dim=1) → values, indices: both (2, 2).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/topk?tab=animate

torch.topk(x, 2, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.topk, topk, top-k, pytorch, values and indices, top-5 accuracy, sorting, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 4). What does torch.topk(x, 2, dim=1) return? A) one (2,) tensor  B) one (2, 2) tensor  C) two (2, 2) tensors Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/topk.jpg
- Video: frontend/public/reels/torch/topk.mp4
