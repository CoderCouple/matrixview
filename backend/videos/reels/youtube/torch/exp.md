# PyTorch: exp

## Title (pick one; first = recommended)

1. torch.exp in 60 seconds: can e^x ever be negative? #Shorts  (recommended)
2. torch.exp visualized: negatives in, small positives out #Shorts
3. Why torch.exp(89.) is inf: the softmax overflow trap #Shorts

## Description

```
How torch.exp works: every element goes through the curve e^x on its own, so a (2, 3) tensor stays (2, 3). Negative inputs become small positives, 0 becomes exactly 1, and large inputs explode, overflowing to inf at about 89 in float32.

Quiz: Can torch.exp(x) ever be negative?
A) Yes, for negative x  B) Only for x ‹ −1  C) No, never  D) Only for integers
(answer in the video)

Gotcha: Big inputs overflow to inf. torch.exp(torch.tensor([88.])) → tensor([1.6516e+38]); torch.exp(torch.tensor([89.])) → tensor([inf]).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/exp?tab=animate

torch.exp(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.exp, exp, exponential, elementwise, softmax, overflow, float32, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Can torch.exp(x) ever be negative? A) Yes, for negative x  B) Only for x ‹ −1  C) No, never  D) Only for integers Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/exp.jpg
- Video: frontend/public/reels/torch/exp.mp4
