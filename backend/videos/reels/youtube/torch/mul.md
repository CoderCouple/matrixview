# PyTorch: mul

## Title (pick one; first = recommended)

1. torch.mul in 60 seconds: (3,1) * (1,4) builds a times table #Shorts  (recommended)
2. Elementwise multiply vs matmul: * is not @ #Shorts
3. What shape does (3,1) * (1,4) give? Broadcasting explained #Shorts

## Description

```
How torch.mul works: it multiplies matching cells, element by element, after broadcasting. A (3, 1) column times a (1, 4) row stretches both size-1 dimensions and gives a (3, 4) times table. For a matrix product use @ instead.

Quiz: What shape does (3, 1) * (1, 4) give?
A) (3, 1)  B) (1, 4)  C) (3, 4)  D) an error
(answer in the video)

Gotcha: a * b is elementwise. a * b → elementwise, cell by cell; a @ b → matrix product.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/mul?tab=animate

torch.mul(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.mul, elementwise multiplication, broadcasting, outer product, matmul vs mul, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What shape does (3, 1) * (1, 4) give? A) (3, 1)  B) (1, 4)  C) (3, 4)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/mul.jpg
- Video: frontend/public/reels/torch/mul.mp4
