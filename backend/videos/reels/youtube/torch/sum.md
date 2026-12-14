# PyTorch: sum

## Title (pick one; first = recommended)

1. torch.sum in 60 seconds: does dim=1 sum rows or columns? #Shorts  (recommended)
2. x.sum(dim=1) visualized: which dimension disappears? #Shorts
3. keepdim=True explained with torch.sum #Shorts

## Description

```
How torch.sum works along a dimension: with dim=1 each row of a (2, 3) tensor collapses into one number, so the result has shape (2,). The summed dimension disappears unless you pass keepdim=True, which keeps it as size 1: (2, 1).

Quiz: x is (2, 3). What shape is x.sum(dim=1)?
A) (3,)  B) (2,)  C) (2, 1)  D) ()
(answer in the video)

Gotcha: Normalising rows? Use keepdim=True. x / x.sum(1) → (2, 3) / (2,): error; x / x.sum(1, keepdim=True) → (2, 3) / (2, 1): every row normalised.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/sum?tab=animate

torch.sum(x, dim=1, keepdim=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.sum, sum dim, keepdim, reduction, tensor shapes, normalize rows, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3). What shape is x.sum(dim=1)? A) (3,)  B) (2,)  C) (2, 1)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/sum.jpg
- Video: frontend/public/reels/torch/sum.mp4
