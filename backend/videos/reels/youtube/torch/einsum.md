# PyTorch: einsum

## Title (pick one; first = recommended)

1. torch.einsum in 60 seconds: which letters get summed? #Shorts  (recommended)
2. einsum 'ij,jk→ik' visualized: matrix multiply with letters #Shorts
3. What shape does einsum 'ij,jk→ik' give? #Shorts

## Description

```
How torch.einsum works: every letter names an axis, letters after the arrow survive in order, and letters that appear only on the left are summed away. 'ij,jk→ik' with (2, 3) and (3, 2) is a matrix product with shape (2, 2). 'ij→i' gives row sums and 'ij→ji' is a transpose.

Quiz: a is (2, 3), b is (3, 2). Shape of torch.einsum('ij,jk→ik', a, b)?
A) (2, 3)  B) (2, 2)  C) (3, 3)  D) (2, 3, 2)
(answer in the video)

Gotcha: Dropped letter = summed, not picked. einsum('ij→i', a) → row sums: [3, 12]; einsum('ij→ji', a) → transpose: shape (3, 2).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/linear-algebra/einsum?tab=animate

torch.einsum('ij,jk→ik', a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.einsum, einsum, einstein summation, pytorch, matrix multiplication, tensor shapes, transpose, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: a is (2, 3), b is (3, 2). Shape of torch.einsum('ij,jk→ik', a, b)? A) (2, 3)  B) (2, 2)  C) (3, 3)  D) (2, 3, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/einsum.jpg
- Video: frontend/public/reels/torch/einsum.mp4
