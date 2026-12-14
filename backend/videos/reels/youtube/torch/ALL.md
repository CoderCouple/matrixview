# PyTorch: abs

## Title (pick one; first = recommended)

1. torch.abs in 60 seconds: negatives flip, positives stay #Shorts  (recommended)
2. torch.abs visualized: the V-shaped function #Shorts
3. The int8 trap: torch.abs(-128) is still -128 #Shorts

## Description

```
How torch.abs works: every element is replaced by its distance from zero, so negatives flip to positive and everything else is unchanged. It is elementwise, so a (2, 4) tensor gives a (2, 4) result. Watch out for int8: abs(-128) overflows and stays -128.

Quiz: What is torch.abs(torch.tensor([-2.5, 2.5]))?
A) [-2.5, 2.5]  B) [2.5, 2.5]  C) [2.5, -2.5]  D) [0, 5]
(answer in the video)

Gotcha: int8 overflow: −128 stays −128. x.abs() → float -128 gives 128; x.to(torch.int8).abs() → int8 -128 gives -128.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/abs?tab=animate

torch.abs(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.abs, abs, absolute value, elementwise, int8 overflow, L1 loss, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.abs(torch.tensor([-2.5, 2.5]))? A) [-2.5, 2.5]  B) [2.5, 2.5]  C) [2.5, -2.5]  D) [0, 5] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/abs.jpg
- Video: frontend/public/reels/torch/abs.mp4


---

# PyTorch: add

## Title (pick one; first = recommended)

1. torch.add in 60 seconds: broadcasting (3,4) + (4,) #Shorts  (recommended)
2. Broadcasting explained: why (3,4) + (4,) works #Shorts
3. Which tensor addition fails? Broadcasting rules #Shorts

## Description

```
How torch.add broadcasts: shapes are lined up from the right; a missing or size-1 dimension stretches to match. A (3, 4) matrix plus a (4,) vector reuses the vector for every row and gives (3, 4).

Quiz: Which addition raises a shape error?
A) (3, 4) + (4,)  B) (3, 4) + (3, 1)  C) (3, 4) + (3,)
(answer in the video)

Gotcha: Shapes align from the right. x + torch.ones(3) → error: 4 vs 3; x + torch.ones(3, 1) → one value per row.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/add?tab=animate

torch.add(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.add, broadcasting, tensor addition, shape mismatch, unsqueeze, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Which addition raises a shape error? A) (3, 4) + (4,)  B) (3, 4) + (3, 1)  C) (3, 4) + (3,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/add.jpg
- Video: frontend/public/reels/torch/add.mp4


---

# PyTorch: arange

## Title (pick one; first = recommended)

1. torch.arange in 60 seconds: why 10 is NOT included #Shorts  (recommended)
2. torch.arange(0, 10, 2) visualized: counting up, end excluded #Shorts
3. torch.arange vs linspace: the fractional step trap #Shorts

## Description

```
How torch.arange works: start at start, keep adding step, and stop before end. torch.arange(0, 10, 2) gives [0, 2, 4, 6, 8], always 1-D, with ceil((end - start) / step) values. With a fractional step, rounding can sneak the end back in, so use torch.linspace when you need an exact count.

Quiz: What does torch.arange(0, 10, 2) return?
A) [0, 2, 4, 6, 8, 10]  B) [0, 2, 4, 6, 8]  C) [2, 4, 6, 8, 10]  D) [0, 1, 2, 3, 4]
(answer in the video)

Gotcha: Fractional step? Use linspace. torch.arange(1, 1.3, 0.1) → 4 values: 1.3 sneaks in; torch.linspace(1, 1.3, 4) → exactly 4 values, by design.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/arange?tab=animate

torch.arange(0, 10, 2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.arange, arange, pytorch, torch.linspace, range, tensor shapes, floating point, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.arange(0, 10, 2) return? A) [0, 2, 4, 6, 8, 10]  B) [0, 2, 4, 6, 8]  C) [2, 4, 6, 8, 10]  D) [0, 1, 2, 3, 4] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/arange.jpg
- Video: frontend/public/reels/torch/arange.mp4


---

# PyTorch: argmax

## Title (pick one; first = recommended)

1. torch.argmax in 60 seconds: the position, not the value #Shorts  (recommended)
2. argmax vs max: what does argmax return? #Shorts
3. argmax with dim=1 visualized #Shorts

## Description

```
How torch.argmax works: along dim=1 each row picks the index of its largest value, so a (2, 4) tensor gives (2,) integer positions. Without a dim it returns one index into the flattened tensor.

Quiz: What does torch.argmax(torch.tensor([10., 50., 30.])) return?
A) tensor(50.)  B) tensor(1)  C) tensor(2)
(answer in the video)

Gotcha: No dim? Index into the flat tensor. x.argmax() → 6: an index into the flat tensor; x.argmax(dim=1) → [1, 2]: one per row.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/argmax?tab=animate

torch.argmax(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.argmax, argmax, max vs argmax, predicted class, reduction, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.argmax(torch.tensor([10., 50., 30.])) return? A) tensor(50.)  B) tensor(1)  C) tensor(2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/argmax.jpg
- Video: frontend/public/reels/torch/argmax.mp4


---

# PyTorch: avg_pool2d

## Title (pick one; first = recommended)

1. avg_pool2d in 60 seconds: why 4x4 becomes 2x2 #Shorts  (recommended)
2. Average pooling visualized: every window becomes its mean #Shorts
3. F.avg_pool2d stride defaults to the kernel size! #Shorts

## Description

```
How F.avg_pool2d works: a 2x2 window slides over each map and is replaced by its average, so the top-left window 0, 1, 4, 5 gives 2.5. Batch and channels pass through and each side becomes (H - k) / s + 1, so (1, 1, 4, 4) with kernel 2, stride 2 gives (1, 1, 2, 2).

Quiz: x is (1, 1, 4, 4). What shape is F.avg_pool2d(x, 2, 2)?
A) (1, 1, 2, 2)  B) (1, 1, 3, 3)  C) (1, 1, 4, 4)  D) (1, 1, 8, 8)
(answer in the video)

Gotcha: Stride defaults to the kernel size. F.avg_pool2d(x, 2) → stride=2: (1, 1, 2, 2); F.avg_pool2d(x, 2, stride=1) → overlapping: (1, 1, 3, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/avg_pool2d?tab=animate

F.avg_pool2d(x, 2, 2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
avg_pool2d, average pooling, torch.nn.functional, pooling, CNN, stride, kernel size, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (1, 1, 4, 4). What shape is F.avg_pool2d(x, 2, 2)? A) (1, 1, 2, 2)  B) (1, 1, 3, 3)  C) (1, 1, 4, 4)  D) (1, 1, 8, 8) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/avg_pool2d.jpg
- Video: frontend/public/reels/torch/avg_pool2d.mp4


---

# PyTorch: bmm

## Title (pick one; first = recommended)

1. torch.bmm in 60 seconds: one matmul per batch #Shorts  (recommended)
2. Batched matrix multiplication, visualized: (2,2,3) @ (2,3,2) #Shorts
3. torch.bmm never broadcasts! Use matmul instead #Shorts

## Description

```
How torch.bmm works: batch n of a is multiplied with batch n of b, as an ordinary matmul, and batches never mix. The batch sizes must be equal and the inner sizes must match, so (2, 2, 3) with (2, 3, 2) gives (2, 2, 2). bmm needs exactly 3-D inputs and never broadcasts; use torch.matmul to share one matrix across a batch.

Quiz: In torch.bmm(a, b), which matrices make out[1]?
A) a[0] and b[1]  B) a[1] and b[1]  C) all of a with all of b  D) a[1] and b[0]
(answer in the video)

Gotcha: bmm never broadcasts. torch.bmm(a, w) → w is (3, 2): error, needs 3-D; torch.matmul(a, w) → broadcasts w → (2, 2, 2).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/linear-algebra/bmm?tab=animate

torch.bmm(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.bmm, bmm, batched matmul, matrix multiplication, torch.matmul, broadcasting, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: In torch.bmm(a, b), which matrices make out[1]? A) a[0] and b[1]  B) a[1] and b[1]  C) all of a with all of b  D) a[1] and b[0] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/bmm.jpg
- Video: frontend/public/reels/torch/bmm.mp4


---

# PyTorch: cat

## Title (pick one; first = recommended)

1. torch.cat in 60 seconds: sizes add along the dim #Shorts  (recommended)
2. torch.cat vs torch.stack: (4,3) or (2,2,3)? #Shorts
3. Concatenate tensors visualized with torch.cat #Shorts

## Description

```
How torch.cat works: tensors are joined end to end along an existing dimension, so the sizes along that dimension add. Two (2, 3) tensors joined along dim 0 give (4, 3); stack would create a new dimension instead.

Quiz: a and b are (2, 3). Shape of torch.cat([a, b], dim=0)?
A) (2, 2, 3)  B) (4, 3)  C) (2, 6)
(answer in the video)

Gotcha: cat joins, stack adds a dim. torch.cat([a, b]) → shape (4, 3); torch.stack([a, b]) → shape (2, 2, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/cat?tab=animate

torch.cat([a, b], dim=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.cat, concatenate, torch.stack, cat vs stack, join tensors, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: a and b are (2, 3). Shape of torch.cat([a, b], dim=0)? A) (2, 2, 3)  B) (4, 3)  C) (2, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/cat.jpg
- Video: frontend/public/reels/torch/cat.mp4


---

# PyTorch: chunk

## Title (pick one; first = recommended)

1. torch.chunk in 60 seconds: why 5 into 2 gives sizes 3 and 2 #Shorts  (recommended)
2. torch.chunk visualized: cut a tensor into pieces #Shorts
3. torch.chunk(4) on 6 elements gives only 3 pieces! #Shorts

## Description

```
How torch.chunk works: it cuts a tensor into a number of pieces along one dimension, and each piece is a view, not a copy. chunk(x, 2, dim=1) turns a (2, 4) tensor into two (2, 2) pieces. The piece size rounds up, so 5 elements give sizes 3 and 2, and 6 elements into 4 give only 3 pieces.

Quiz: What does torch.arange(5).chunk(2) return?
A) two pieces of 2.5  B) sizes 3 and 2  C) sizes 2 and 3  D) an error
(answer in the video)

Gotcha: The piece size rounds up. torch.arange(5).chunk(2) → sizes 3 and 2; torch.arange(6).chunk(4) → only 3 pieces: 2, 2, 2.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/chunk?tab=animate

torch.chunk(x, 2, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.chunk, chunk, pytorch, split tensor, tensor shapes, views, torch.split, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.arange(5).chunk(2) return? A) two pieces of 2.5  B) sizes 3 and 2  C) sizes 2 and 3  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/chunk.jpg
- Video: frontend/public/reels/torch/chunk.mp4


---

# PyTorch: clamp

## Title (pick one; first = recommended)

1. torch.clamp in 60 seconds: a floor and a ceiling for every value #Shorts  (recommended)
2. torch.clamp visualized: why clamp(x, min=0) is relu #Shorts
3. What does 5 become in clamp(x, -1, 2)? #Shorts

## Description

```
How torch.clamp works: values below min are raised to min, values above max are lowered to max, and everything in between passes through. The shape never changes, (2, 4) stays (2, 4), but clipped values get zero gradient.

Quiz: torch.clamp(x, min=-1, max=2). What does 5 become?
A) -1  B) 2  C) 5  D) 0
(answer in the video)

Gotcha: Clipped values get zero gradient. x.clamp(-1, 2) → grad of clipped values: 0; x.clamp(min=0) → same as torch.relu(x).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/clamp?tab=animate

torch.clamp(x, min=-1.0, max=2.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.clamp, clamp, clip, relu, gradient, pytorch, tensor shapes, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: torch.clamp(x, min=-1, max=2). What does 5 become? A) -1  B) 2  C) 5  D) 0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/clamp.jpg
- Video: frontend/public/reels/torch/clamp.mp4


---

# PyTorch: conv1d

## Title (pick one; first = recommended)

1. conv1d in 60 seconds: a sliding window, visualized #Shorts  (recommended)
2. Why is conv1d's output shorter? L - k + 1 explained #Shorts
3. F.conv1d needs (N, C, L): the shape trap #Shorts

## Description

```
How torch.nn.functional.conv1d works: a kernel slides along the sequence, and at each position the values under it are multiplied by the weights and added up. Without padding the output length is L - k + 1, so a length-6 signal with a width-3 kernel gives 4 outputs.

Quiz: x is (1, 1, 6), w is (1, 1, 3). Output length of F.conv1d(x, w)?
A) 6  B) 4  C) 3  D) 8
(answer in the video)

Gotcha: Needs (N, C, L), not (L,). F.conv1d(torch.arange(6.), w) → RuntimeError: input is 1-D; x = torch.arange(6.).reshape(1, 1, 6) → (N, C_in, L).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/conv1d?tab=animate

F.conv1d(x, weight, stride=1, padding=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
conv1d, F.conv1d, torch.nn.functional, 1d convolution, sliding window, kernel, padding, tensor shapes, pytorch tutorial, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (1, 1, 6), w is (1, 1, 3). Output length of F.conv1d(x, w)? A) 6  B) 4  C) 3  D) 8 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/conv1d.jpg
- Video: frontend/public/reels/torch/conv1d.mp4


---

# PyTorch: conv2d

## Title (pick one; first = recommended)

1. conv2d in 60 seconds: why 4×4 becomes 2×2 #Shorts  (recommended)
2. Convolution visualized: slide, multiply, add up #Shorts
3. 6×6 image, 3×3 kernel: what size comes out? #Shorts

## Description

```
How F.conv2d works: a small kernel slides over the input, and at each stop the overlapping values are multiplied and added into one output number. Each side shrinks to H − k + 1, so a 4×4 input with a 3×3 kernel gives 2×2, unless you add padding.

Quiz: A 6×6 input, a 3×3 kernel, stride 1, no padding. Output size?
A) 6×6  B) 4×4  C) 3×3
(answer in the video)

Gotcha: No padding? The image shrinks. F.conv2d(x, w) → 28×28 → 26×26; F.conv2d(x, w, padding=1) → 28×28 → 28×28.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/conv2d?tab=animate

F.conv2d(x, weight, stride=1, padding=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
conv2d, F.conv2d, convolution, CNN, kernel, padding, stride, output size, pytorch, PyTorch, tensor shapes, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: A 6×6 input, a 3×3 kernel, stride 1, no padding. Output size? A) 6×6  B) 4×4  C) 3×3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/conv2d.jpg
- Video: frontend/public/reels/torch/conv2d.mp4


---

# PyTorch: cumsum

## Title (pick one; first = recommended)

1. torch.cumsum in 60 seconds: a running total, visualized #Shorts  (recommended)
2. torch.cumsum keeps the shape: (2, 4) in, (2, 4) out #Shorts
3. torch.cumsum without dim is an error! #Shorts

## Description

```
How torch.cumsum works: it walks along a dimension keeping a running total, so each output is the sum of everything up to that position. Nothing collapses, so a (2, 4) tensor gives a (2, 4) result, and the last entry of each row is that row's sum. Unlike NumPy, dim is required.

Quiz: x is (2, 4). What shape is torch.cumsum(x, dim=1)?
A) (2,)  B) (4,)  C) (2, 4)  D) (8,)
(answer in the video)

Gotcha: No dim? It's an error. torch.cumsum(x) → TypeError: missing dim; torch.cumsum(x, dim=1) → per row, shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/cumsum?tab=animate

torch.cumsum(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.cumsum, cumsum, cumulative sum, running total, prefix sum, pytorch, tensor shapes, pytorch tutorial, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 4). What shape is torch.cumsum(x, dim=1)? A) (2,)  B) (4,)  C) (2, 4)  D) (8,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/cumsum.jpg
- Video: frontend/public/reels/torch/cumsum.mp4


---

# PyTorch: div

## Title (pick one; first = recommended)

1. torch.div in 60 seconds: why 7 / 2 is 3.5, not 3 #Shorts  (recommended)
2. Tensor division with broadcasting, visualized #Shorts
3. Divide by zero in PyTorch? No error, just inf and nan #Shorts

## Description

```
How torch.div works: matching cells are divided element by element, with broadcasting, so a (2, 3) matrix divided by a (3,) vector divides each column by its own number. Slash is true division and always returns floats, and dividing by zero silently gives inf or nan.

Quiz: What is torch.tensor([7]) / torch.tensor([2])?
A) tensor([3])  B) tensor([3.5000])  C) tensor([4])  D) an error
(answer in the video)

Gotcha: Divide by zero? No error. x / 0 → inf, or nan for 0 / 0; x / (y + 1e-8) → safe with an epsilon.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/div?tab=animate

torch.div(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.div, division, true division, floor division, broadcasting, divide by zero, inf nan, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.tensor([7]) / torch.tensor([2])? A) tensor([3])  B) tensor([3.5000])  C) tensor([4])  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/div.jpg
- Video: frontend/public/reels/torch/div.mp4


---

# PyTorch: dot

## Title (pick one; first = recommended)

1. torch.dot in 60 seconds: multiply pairwise, then add #Shorts  (recommended)
2. What shape does torch.dot return? The 0-D tensor explained #Shorts
3. torch.dot only takes 1-D tensors: use @ for matrices #Shorts

## Description

```
How torch.dot works: it multiplies two equal-length vectors pair by pair and adds the products, so [1, 2, 3] dot [4, 5, 6] is 4 + 10 + 18 = 32. The shared axis is summed away, giving a 0-D tensor of shape (). torch.dot only accepts 1-D tensors; use @ for matrices.

Quiz: a and b are (3,). What shape is torch.dot(a, b)?
A) (3,)  B) (3, 3)  C) (), a scalar  D) (1,)
(answer in the video)

Gotcha: torch.dot is 1-D only. torch.dot(A, b) → error: 1D tensors expected; A @ B → matrix product.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/linear-algebra/dot?tab=animate

torch.dot(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.dot, pytorch, dot product, 0-D tensor, scalar, matmul, @ operator, linear algebra, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: a and b are (3,). What shape is torch.dot(a, b)? A) (3,)  B) (3, 3)  C) (), a scalar  D) (1,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/dot.jpg
- Video: frontend/public/reels/torch/dot.mp4


---

# PyTorch: dropout

## Title (pick one; first = recommended)

1. Dropout in 60 seconds: why survivors get doubled #Shorts  (recommended)
2. torch dropout visualized: zeros, twos and the same average #Shorts
3. F.dropout keeps dropping at test time?! The training=True trap #Shorts

## Description

```
How dropout works: each element is zeroed with probability p, and every survivor is scaled by 1/(1−p), so with p = 0.5 a tensor of ones becomes zeros and twos with the same average. The shape never changes, and F.dropout defaults to training=True, so pass training=self.training.

Quiz: With p = 0.5, what happens to an element that is **not** dropped?
A) It stays the same  B) It is doubled  C) It is halved  D) It becomes 1
(answer in the video)

Gotcha: F.dropout defaults to training=True. F.dropout(h, 0.5) → still drops in eval mode; F.dropout(h, 0.5, training=self.training) → off after model.eval().

Try it yourself: https://matrixview-puce.vercel.app/pytorch/activation/dropout?tab=animate

F.dropout(x, p=0.5, training=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch dropout, F.dropout, nn.Dropout, dropout, regularization, inverted dropout, model.eval, pytorch, deep learning, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: With p = 0.5, what happens to an element that is **not** dropped? A) It stays the same  B) It is doubled  C) It is halved  D) It becomes 1 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/dropout.jpg
- Video: frontend/public/reels/torch/dropout.mp4


---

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


---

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


---

# PyTorch: expand

## Title (pick one; first = recommended)

1. torch expand in 60 seconds: (3, 1) to (3, 4) with zero copies #Shorts  (recommended)
2. PyTorch expand vs repeat: view or copy? #Shorts
3. Why does expand(3, 4) fail on a (3, 2) tensor? #Shorts

## Description

```
How Tensor.expand works: every size-1 axis stretches to the target size by reusing the same memory with stride 0, so a (3, 1) column becomes a (3, 4) view with nothing copied. Only size-1 axes can grow; use repeat when you need real copies.

Quiz: Which call fails?
A) zeros(3, 1).expand(3, 5)  B) zeros(1, 5).expand(4, 5)  C) zeros(3, 2).expand(3, 4)
(answer in the video)

Gotcha: Only size-1 axes can expand. zeros(3, 2).expand(3, 4) → RuntimeError: size 2 can't grow; zeros(3, 2).repeat(1, 2) → a real (3, 4) copy.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/expand?tab=animate

x.expand(*(3, 4))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.expand, pytorch expand, expand vs repeat, broadcasting, stride, tensor view, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Which call fails? A) zeros(3, 1).expand(3, 5)  B) zeros(1, 5).expand(4, 5)  C) zeros(3, 2).expand(3, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/expand.jpg
- Video: frontend/public/reels/torch/expand.mp4


---

# PyTorch: eye

## Title (pick one; first = recommended)

1. torch.eye in 60 seconds: the identity matrix, visualized #Shorts  (recommended)
2. How many ones are in torch.eye(4)? #Shorts
3. torch.eye(3, 4) is not square! Identity matrices explained #Shorts

## Description

```
How torch.eye works: it builds an n by n grid of zeros and puts a one wherever the row equals the column, so torch.eye(4) has shape (4, 4) with four ones among sixteen cells. Multiplying by it changes nothing, and torch.eye(3, 4) gives a non-square (3, 4) matrix.

Quiz: How many ones does torch.eye(4) contain?
A) 16  B) 4  C) 8  D) 1
(answer in the video)

Gotcha: eye(3, 4) is not square. torch.eye(4) → (4, 4): square, float ones; torch.eye(3, 4) → (3, 4): ones on the leading diagonal.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/eye?tab=animate

torch.eye(4)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.eye, identity matrix, eye, diagonal, pytorch, tensor creation, tensor shapes, linear algebra, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: How many ones does torch.eye(4) contain? A) 16  B) 4  C) 8  D) 1 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/eye.jpg
- Video: frontend/public/reels/torch/eye.mp4


---

# PyTorch: flatten

## Title (pick one; first = recommended)

1. torch.flatten in 60 seconds: any shape into one line #Shorts  (recommended)
2. torch.flatten forgot start_dim=1? Your batch is gone #Shorts
3. What shape does torch.flatten give for (32, 3, 8, 8)? #Shorts

## Description

```
How torch.flatten works: it reads the tensor in row-major order and lays every element out in one line, so (2, 3, 2) becomes (12,). By default start_dim=0 merges the batch axis too; pass start_dim=1 to keep one row per sample, e.g. (32, 3, 8, 8) → (32, 192).

Quiz: x is (32, 3, 8, 8). What is torch.flatten(x).shape?
A) (32, 192)  B) (6144,)  C) (32, 3, 64)
(answer in the video)

Gotcha: Keep the batch: start_dim=1. x.flatten() → (32, 3, 8, 8) → (6144,); x.flatten(start_dim=1) → (32, 192): one row each.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/flatten?tab=animate

torch.flatten(x, start_dim=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.flatten, flatten, pytorch, start_dim, row-major order, reshape, tensor shapes, CNN features, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (32, 3, 8, 8). What is torch.flatten(x).shape? A) (32, 192)  B) (6144,)  C) (32, 3, 64) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/flatten.jpg
- Video: frontend/public/reels/torch/flatten.mp4


---

# PyTorch: flip

## Title (pick one; first = recommended)

1. torch.flip in 60 seconds: mirror a tensor along any dim #Shorts  (recommended)
2. torch.flip visualized: dims=[1] reverses every row #Shorts
3. Why x[::-1] fails in PyTorch (use torch.flip) #Shorts

## Description

```
How torch.flip works: it reverses the order of elements along each dim you list, so dims=[1] reads every row of a (2, 4) tensor right to left. The shape never changes, and unlike NumPy, PyTorch returns a copy. Flipping both axes is a 180 degree rotation, and negative-step slicing like x[::-1] raises a ValueError.

Quiz: What does torch.flip(x, dims=[0, 1]) give for a matrix?
A) Its transpose  B) A 180° rotation  C) The original matrix  D) A 90° rotation
(answer in the video)

Gotcha: No negative steps in torch. x[::-1] → ValueError: step must be › 0; x.flip(0) → reverses dim 0.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/flip?tab=animate

torch.flip(x, (1,))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.flip, pytorch flip, reverse tensor, flip tensor, dims, negative stride, tensor shapes, pytorch, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.flip(x, dims=[0, 1]) give for a matrix? A) Its transpose  B) A 180° rotation  C) The original matrix  D) A 90° rotation Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/flip.jpg
- Video: frontend/public/reels/torch/flip.mp4


---

# PyTorch: full

## Title (pick one; first = recommended)

1. torch.full in 60 seconds: why full((2, 2), 7) is int64 #Shorts  (recommended)
2. torch.full visualized: one value in every cell #Shorts
3. torch.full dtype trap: 7 vs 7. #Shorts

## Description

```
How torch.full works: it builds a new tensor of the size you pass and puts the same fill value in every cell, so torch.full((2, 3), 7.) is a (2, 3) grid of sevens. The dtype follows the fill value: 7. gives float32, but a plain 7 gives int64.

Quiz: What is the dtype of torch.full((2, 2), 7)?
A) torch.float32  B) torch.int64  C) torch.float64  D) torch.int32
(answer in the video)

Gotcha: The dtype follows the fill value. torch.full((2, 2), 7) → int64, not float; torch.full((2, 2), 7.) → float32.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/full?tab=animate

torch.full((2, 3), 7.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.full, pytorch full, tensor creation, dtype, int64, float32, tensor shapes, torch.ones, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is the dtype of torch.full((2, 2), 7)? A) torch.float32  B) torch.int64  C) torch.float64  D) torch.int32 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/full.jpg
- Video: frontend/public/reels/torch/full.mp4


---

# PyTorch: gather

## Title (pick one; first = recommended)

1. torch.gather in 60 seconds: each row picks its own columns #Shorts  (recommended)
2. torch.gather visualized: why the output has index's shape #Shorts
3. torch.gather RuntimeError? Your index needs unsqueeze #Shorts

## Description

```
How torch.gather works: along dim=1, each row of index lists which columns to read from the same row of x, so out[i][j] = x[i][index[i][j]]. The output always takes index's shape, and index must have as many dims as x, so a (N,) index needs unsqueeze(1).

Quiz: x is (4, 10), index is (4, 3). What shape is torch.gather(x, 1, index)?
A) (4, 10)  B) (4, 3)  C) (3, 10)  D) (12,)
(answer in the video)

Gotcha: index needs the same number of dims. x.gather(1, idx) → idx (3,): RuntimeError; x.gather(1, idx.unsqueeze(1)) → idx (3, 1): out (3, 1).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/gather?tab=animate

torch.gather(x, 1, index)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.gather, gather, pytorch, indexing, index tensor, unsqueeze, cross entropy, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (4, 10), index is (4, 3). What shape is torch.gather(x, 1, index)? A) (4, 10)  B) (4, 3)  C) (3, 10)  D) (12,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/gather.jpg
- Video: frontend/public/reels/torch/gather.mp4


---

# PyTorch: gt

## Title (pick one; first = recommended)

1. torch.gt in 60 seconds: is 3 › 3 True or False? #Shorts  (recommended)
2. Boolean masks visualized: x › 0 in PyTorch #Shorts
3. torch.gt explained: strict comparison and bool dtype #Shorts

## Description

```
How torch.gt works: every element is compared with the threshold and the result is a boolean mask of the same shape. The comparison is strict, so the threshold itself gives False; call .float() on the mask before averaging it.

Quiz: What is torch.tensor([3.]) › 3?
A) tensor([True])  B) tensor([False])  C) tensor([1.])  D) an error
(answer in the video)

Gotcha: Convert the mask before averaging. (x › 0).mean() → error: bool has no mean; (x › 0).float().mean() → tensor(0.5000).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/gt?tab=animate

torch.gt(x, 0.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.gt, greater than, boolean mask, comparison, bool dtype, pytorch, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.tensor([3.]) › 3? A) tensor([True])  B) tensor([False])  C) tensor([1.])  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/gt.jpg
- Video: frontend/public/reels/torch/gt.mp4


---

# PyTorch: index_select

## Title (pick one; first = recommended)

1. torch.index_select in 60 seconds: pick whole rows by index #Shorts  (recommended)
2. index_select visualized: why repeated indices copy rows twice #Shorts
3. What shape does index_select give? (10, 6) to (3, 6) #Shorts

## Description

```
How torch.index_select works: each entry of a 1-D index copies one whole slice along dim, in the order listed, and repeats are allowed. Only the selected dimension changes, to len(index), so selecting rows [2, 0, 2] of a (3, 4) tensor gives (3, 4).

Quiz: x is (10, 6), idx = [4, 4, 1]. Shape of torch.index_select(x, 0, idx)?
A) (3,)  B) (3, 6)  C) (10, 3)  D) (2, 6)
(answer in the video)

Gotcha: The index must be 1-D. idx = torch.tensor([[2, 0]]) → 2-D: index_select raises an error; idx = torch.tensor([2, 0]) → 1-D: rows 2 and 0, shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/index_select?tab=animate

torch.index_select(x, 0, index)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.index_select, index_select, pytorch indexing, select rows, tensor shapes, dim, gather vs index_select, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (10, 6), idx = [4, 4, 1]. Shape of torch.index_select(x, 0, idx)? A) (3,)  B) (3, 6)  C) (10, 3)  D) (2, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/index_select.jpg
- Video: frontend/public/reels/torch/index_select.mp4


---

# PyTorch: layer_norm

## Title (pick one; first = recommended)

1. Layer norm in 60 seconds: why [1,2,3,4] and [2,4,6,8] match #Shorts  (recommended)
2. F.layer_norm visualized: subtract the mean, divide by std #Shorts
3. Layer norm uses biased variance! torch layer_norm explained #Shorts

## Description

```
How layer norm works: each row gets its own mean and standard deviation, is centred on zero and divided by its spread, so every row ends with mean 0 and std 1 and the shape stays (2, 4). Because it removes scale, [1, 2, 3, 4] and [2, 4, 6, 8] normalize to the same values; note the variance divides by n, not n - 1.

Quiz: Rows [1, 2, 3, 4] and [2, 4, 6, 8] go through layer norm. Then…
A) Row 2 is twice row 1  B) Both rows are the same  C) Both rows are all zeros
(answer in the video)

Gotcha: Variance divides by n, not n − 1. x[0].std() → 1.29: divides by n − 1; x[0].std(unbiased=False) → 1.12: what layer norm uses.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/layer_norm?tab=animate

F.layer_norm(x, x.shape[-1:])

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
layer norm, F.layer_norm, torch.nn.functional, LayerNorm, normalization, transformers, mean and std, biased variance, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Rows [1, 2, 3, 4] and [2, 4, 6, 8] go through layer norm. Then… A) Row 2 is twice row 1  B) Both rows are the same  C) Both rows are all zeros Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/layer_norm.jpg
- Video: frontend/public/reels/torch/layer_norm.mp4


---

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


---

# PyTorch: linspace

## Title (pick one; first = recommended)

1. torch.linspace in 60 seconds: steps counts points, not gaps #Shorts  (recommended)
2. torch.linspace(0, 1, 5): why the gap is 0.25, not 0.2 #Shorts
3. linspace vs arange: both ends included, visualized #Shorts

## Description

```
How torch.linspace works: it returns exactly steps evenly spaced values from start to end, both ends included. With 5 points there are only 4 gaps, so torch.linspace(0, 2, 5) is [0, 0.5, 1, 1.5, 2] with shape (5,).

Quiz: What is the gap between points in torch.linspace(0, 1, 5)?
A) 0.2  B) 0.25  C) 0.5  D) 5
(answer in the video)

Gotcha: steps counts points, not gaps. torch.linspace(0, 10, 10) → 0, 1.11, 2.22, ..., 10; torch.linspace(0, 10, 11) → 0, 1, 2, ..., 10.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/linspace?tab=animate

torch.linspace(0.0, 2.0, 5)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.linspace, linspace, pytorch, evenly spaced, arange vs linspace, tensor creation, tensor shapes, off by one, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is the gap between points in torch.linspace(0, 1, 5)? A) 0.2  B) 0.25  C) 0.5  D) 5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/linspace.jpg
- Video: frontend/public/reels/torch/linspace.mp4


---

# PyTorch: log

## Title (pick one; first = recommended)

1. torch.log in 60 seconds: when is the log negative? #Shorts  (recommended)
2. torch.log visualized: the natural log, element by element #Shorts
3. torch.log(0) is -inf! The epsilon trick explained #Shorts

## Description

```
How torch.log works: it applies the natural logarithm to every element, crossing zero at x = 1, going negative for 0 ‹ x ‹ 1 and growing ever slower above 1. The shape never changes, so a (2, 4) tensor gives a (2, 4) result. log(0) is -inf and log of a negative number is nan, so add a small epsilon inside the log.

Quiz: For which inputs is torch.log(x) negative?
A) x ‹ 0  B) 0 ‹ x ‹ 1  C) x › 1  D) never
(answer in the video)

Gotcha: log(0) is -inf. torch.log(p) → -inf where p == 0; torch.log(p + 1e-8) → finite everywhere.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/log?tab=animate

torch.log(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.log, pytorch log, natural logarithm, elementwise, log(0) -inf, nan, epsilon, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: For which inputs is torch.log(x) negative? A) x ‹ 0  B) 0 ‹ x ‹ 1  C) x › 1  D) never Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/log.jpg
- Video: frontend/public/reels/torch/log.mp4


---

# PyTorch: masked_fill

## Title (pick one; first = recommended)

1. masked_fill in 60 seconds: overwrite where the mask is True #Shorts  (recommended)
2. PyTorch masked_fill visualized: True replaces, False keeps #Shorts
3. Why your integer mask breaks masked_fill #Shorts

## Description

```
How Tensor.masked_fill works: wherever the boolean mask is True the element is overwritten with the fill value, and wherever it is False x is kept. The shape never changes, so a (2, 3) tensor stays (2, 3); the mask only has to broadcast to x's shape and must be boolean.

Quiz: Where mask is True, what does masked_fill do?
A) The element is kept  B) It's replaced with -1  C) It's removed from x
(answer in the video)

Gotcha: The mask must be boolean. x.masked_fill(mask.int(), -1) → RuntimeError: needs a bool mask; x.masked_fill(mask, -1) → bool mask, shape (2, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/masked_fill?tab=animate

x.masked_fill(mask, -1.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
masked_fill, torch masked_fill, pytorch, boolean mask, attention mask, broadcasting, tensor shapes, torch.where, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Where mask is True, what does masked_fill do? A) The element is kept  B) It's replaced with -1  C) It's removed from x Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/masked_fill.jpg
- Video: frontend/public/reels/torch/masked_fill.mp4


---

# PyTorch: matmul

## Title (pick one; first = recommended)

1. torch.matmul in 60 seconds: why (2,3) @ (3,2) = (2,2) #Shorts  (recommended)
2. Matrix multiplication, visualized: row times column #Shorts
3. What shape does (2,3) @ (3,2) give? torch.matmul explained #Shorts

## Description

```
How torch.matmul works: every output cell is one row of a times one column of b, multiplied pairwise and added up. The inner sizes must match and are summed away, so (2, 3) @ (3, 2) gives (2, 2).

Quiz: What shape does (2, 3) @ (3, 2) give?
A) (3, 3)  B) (2, 2)  C) (3, 2)  D) an error
(answer in the video)

Gotcha: a * b is not matmul. a * b → elementwise, not matmul; a @ b → matrix product.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/linear-algebra/matmul?tab=animate

torch.matmul(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.matmul, matmul, matrix multiplication, @ operator, dot product, tensor shapes, linear algebra, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What shape does (2, 3) @ (3, 2) give? A) (3, 3)  B) (2, 2)  C) (3, 2)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/matmul.jpg
- Video: frontend/public/reels/torch/matmul.mp4


---

# PyTorch: max

## Title (pick one; first = recommended)

1. torch.max with dim returns TWO tensors: values and indices #Shorts  (recommended)
2. torch.max in 60 seconds: a knock-out along each row #Shorts
3. Why torch.max(x, dim=1) + 1 fails #Shorts

## Description

```
How torch.max works with a dim: each row runs a knock-out and returns both the winning values and their indices. A (2, 4) tensor with dim=1 gives values of shape (2,) and int64 indices of shape (2,). Because the result is a pair, unpack it or use .values.

Quiz: What does torch.max(x, dim=1) return?
A) just the max values  B) a pair: values and indices  C) one flat index
(answer in the video)

Gotcha: With a dim, it's a pair. torch.max(x, dim=1) + 1 → TypeError: it's a tuple; torch.max(x, dim=1).values + 1 → tensor([8., 9.]).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/max?tab=animate

torch.max(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.max, max, argmax, values and indices, reduction, pytorch, tensor shapes, keepdim, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.max(x, dim=1) return? A) just the max values  B) a pair: values and indices  C) one flat index Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/max.jpg
- Video: frontend/public/reels/torch/max.mp4


---

# PyTorch: max_pool2d

## Title (pick one; first = recommended)

1. max_pool2d in 60 seconds: why 4x4 becomes 2x2 #Shorts  (recommended)
2. Max pooling visualized: each window keeps its max #Shorts
3. F.max_pool2d stride explained: 2x2 vs 3x3 output #Shorts

## Description

```
How F.max_pool2d works: a window slides over each 2-D map and keeps only the largest value in each window. With a 2x2 kernel and stride 2, a (1, 1, 4, 4) map becomes (1, 1, 2, 2); batch and channels pass through. Stride defaults to the kernel size, and stride 1 gives overlapping windows and a (1, 1, 3, 3) result.

Quiz: x is (1, 1, 4, 4). What shape is F.max_pool2d(x, 2, 2)?
A) (1, 1, 3, 3)  B) (1, 1, 2, 2)  C) (1, 1, 4, 4)  D) (2, 2)
(answer in the video)

Gotcha: Stride defaults to the kernel size. F.max_pool2d(x, 2) → stride 2: (1, 1, 2, 2); F.max_pool2d(x, 2, 1) → overlapping: (1, 1, 3, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/max_pool2d?tab=animate

F.max_pool2d(x, 2, 2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
max_pool2d, max pooling, torch.nn.functional, CNN, pooling layer, stride, kernel size, tensor shapes, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (1, 1, 4, 4). What shape is F.max_pool2d(x, 2, 2)? A) (1, 1, 3, 3)  B) (1, 1, 2, 2)  C) (1, 1, 4, 4)  D) (2, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/max_pool2d.jpg
- Video: frontend/public/reels/torch/max_pool2d.mp4


---

# PyTorch: mean

## Title (pick one; first = recommended)

1. torch.mean in 60 seconds: what does dim=1 average? #Shorts  (recommended)
2. x.mean(dim=1) visualized: add each row, divide by n #Shorts
3. Why torch.arange(6).mean() fails: mean needs floats #Shorts

## Description

```
How torch.mean works along a dimension: with dim=1 each row of a (2, 3) tensor is added up and divided by 3, the size of that dimension, so [[1, 2, 6], [3, 5, 7]] gives [3., 5.]. The averaged dimension disappears unless you pass keepdim=True, and mean only works on floating-point tensors.

Quiz: What is x.mean(dim=1) for x = [[1, 2, 6], [3, 5, 7]]?
A) [3., 5.]  B) [2., 3.5, 6.5]  C) [[3.], [5.]]  D) 4.
(answer in the video)

Gotcha: mean needs a float tensor. torch.arange(6).mean() → error: int64 has no mean; torch.arange(6.).mean() → tensor(2.5000).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/mean?tab=animate

torch.mean(x, dim=1, keepdim=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.mean, mean, average, dim, keepdim, reduction, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is x.mean(dim=1) for x = [[1, 2, 6], [3, 5, 7]]? A) [3., 5.]  B) [2., 3.5, 6.5]  C) [[3.], [5.]]  D) 4. Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/mean.jpg
- Video: frontend/public/reels/torch/mean.mp4


---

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


---

# PyTorch: narrow

## Title (pick one; first = recommended)

1. torch.narrow in 60 seconds: length, not end index #Shorts  (recommended)
2. torch.narrow visualized: slice a tensor without copying #Shorts
3. Which slice is torch.narrow(x, 1, 2, 3)? #Shorts

## Description

```
How torch.narrow works: along one dim it keeps length consecutive positions starting at start, so torch.narrow(x, 1, 1, 3) is x[:, 1:4]. Only that dim changes, so a (4, 5) tensor becomes (4, 3), start + length must fit inside the dim, and the result is a view that shares memory with x.

Quiz: Which slice is the same as torch.narrow(x, 1, 2, 3)?
A) x[:, 2:3]  B) x[:, 2:5]  C) x[2:5, :]  D) x[:, 3:5]
(answer in the video)

Gotcha: start + length must fit. torch.narrow(x, 1, 3, 3) → error: 3 + 3 exceeds size 5; torch.narrow(x, 1, 3, 2) → last two columns, shape (4, 2).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/narrow?tab=animate

torch.narrow(x, 1, 1, 3)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.narrow, narrow, pytorch slicing, tensor view, tensor shapes, dim, pytorch indexing, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: Which slice is the same as torch.narrow(x, 1, 2, 3)? A) x[:, 2:3]  B) x[:, 2:5]  C) x[2:5, :]  D) x[:, 3:5] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/narrow.jpg
- Video: frontend/public/reels/torch/narrow.mp4


---

# PyTorch: norm

## Title (pick one; first = recommended)

1. torch.linalg.vector_norm in 60 seconds: the length of every row #Shorts  (recommended)
2. PyTorch norm visualized: square, sum, square root #Shorts
3. Normalising rows in PyTorch? Don't forget keepdim=True #Shorts

## Description

```
How torch.linalg.vector_norm works: square every entry, add them up and take the square root. With dim=1 each row of a (2, 3) tensor is one vector, so [[3, 4, 0], [1, 2, 2]] gives lengths [5, 3] and shape (2,). To normalise rows, divide by x.norm(dim=1, keepdim=True) so the (2, 1) result broadcasts.

Quiz: x is (2, 3). What shape is torch.linalg.vector_norm(x, dim=1)?
A) (3,)  B) (2,)  C) (2, 1)  D) ()
(answer in the video)

Gotcha: Normalise rows with keepdim=True. x / x.norm(dim=1) → (2,) vs (2, 3): size error; x / x.norm(dim=1, keepdim=True) → (2, 1) broadcasts: unit rows.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/norm?tab=animate

torch.linalg.vector_norm(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.linalg.vector_norm, torch.norm, pytorch norm, L2 norm, Euclidean norm, vector length, normalize, keepdim, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3). What shape is torch.linalg.vector_norm(x, dim=1)? A) (3,)  B) (2,)  C) (2, 1)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/norm.jpg
- Video: frontend/public/reels/torch/norm.mp4


---

# PyTorch: ones

## Title (pick one; first = recommended)

1. torch.ones in 60 seconds: the size IS the shape #Shorts  (recommended)
2. torch.ones(2, 3) + 7 is NOT sevens! #Shorts
3. torch.ones vs torch.full, visualized #Shorts

## Description

```
How torch.ones works: it takes only a size and fills every cell with 1, as float32 by default. torch.ones(2, 3) has shape (2, 3) and six elements. To fill with another value, multiply or use torch.full, because adding 7 to ones gives eights.

Quiz: What does torch.ones(2, 3) + 7 contain?
A) six sevens  B) six eights  C) an error
(answer in the video)

Gotcha: + 7 gives eights, not sevens. torch.ones(2, 3) + 7 → all eights; torch.full((2, 3), 7.) → all sevens, shape (2, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/ones?tab=animate

torch.ones((2, 3))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.ones, torch.full, tensor creation, pytorch, float32, tensor shapes, dtype, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.ones(2, 3) + 7 contain? A) six sevens  B) six eights  C) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/ones.jpg
- Video: frontend/public/reels/torch/ones.mp4


---

# PyTorch: ones_like

## Title (pick one; first = recommended)

1. torch.ones_like in 60 seconds: same shape, same dtype, all ones #Shorts  (recommended)
2. torch.ones_like keeps the dtype: int in, int ones out #Shorts
3. What does torch.ones_like(torch.arange(4)) print? #Shorts

## Description

```
How torch.ones_like works: it reads only the shape, dtype and device of x and ignores its values, so every output cell is 1. A (2, 3) input gives a (2, 3) output, and an int64 input gives int64 ones like tensor([1, 1, 1, 1]).

Quiz: x = torch.arange(4) (int64). What does torch.ones_like(x) print?
A) tensor([1., 1., 1., 1.])  B) tensor([1, 1, 1, 1])  C) tensor([0, 1, 2, 3])
(answer in the video)

Gotcha: It keeps the dtype of x. out[0] = 0.5 → stores 0: out is int64; out = out.float() → converts to float32.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/ones_like?tab=animate

torch.ones_like(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.ones_like, ones_like, pytorch, tensor creation, dtype, tensor shapes, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x = torch.arange(4) (int64). What does torch.ones_like(x) print? A) tensor([1., 1., 1., 1.])  B) tensor([1, 1, 1, 1])  C) tensor([0, 1, 2, 3]) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/ones_like.jpg
- Video: frontend/public/reels/torch/ones_like.mp4


---

# PyTorch: outer

## Title (pick one; first = recommended)

1. torch.outer in 60 seconds: (3,) and (4,) make (3, 4) #Shorts  (recommended)
2. The outer product, visualized: a multiplication table #Shorts
3. a * b is NOT the outer product in PyTorch #Shorts

## Description

```
How torch.outer works: every element of a multiplies every element of b, filling a table with one row per element of a and one column per element of b, so (3,) and (4,) give (3, 4). Nothing is summed, the lengths don't have to match, and a[:, None] * b builds the same table by broadcasting.

Quiz: a.shape == (3,), b.shape == (4,). What is torch.outer(a, b).shape?
A) (), one number  B) (4, 3)  C) (3, 4)  D) an error
(answer in the video)

Gotcha: a * b is not outer. a * b → error: sizes 3 and 4 clash; a[:, None] * b → same as outer: (3, 4).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/linear-algebra/outer?tab=animate

torch.outer(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.outer, outer product, pytorch, multiplication table, broadcasting, tensor shapes, linear algebra, vectors, pytorch tutorial, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: a.shape == (3,), b.shape == (4,). What is torch.outer(a, b).shape? A) (), one number  B) (4, 3)  C) (3, 4)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/outer.jpg
- Video: frontend/public/reels/torch/outer.mp4


---

# PyTorch: pad

## Title (pick one; first = recommended)

1. F.pad in 60 seconds: a ring of zeros, (1, 3, 3) to (1, 5, 5) #Shorts  (recommended)
2. PyTorch F.pad order: why (1, 2, 0, 0) pads left and right #Shorts
3. torch.nn.functional.pad visualized #Shorts

## Description

```
How F.pad works: it frames the last axes of a tensor, and constant mode fills the frame with zeros, so (1, 3, 3) padded by (1, 1, 1, 1) becomes (1, 5, 5). The pad list starts from the last axis: the first pair is left and right, the second pair is top and bottom.

Quiz: x is (1, 4, 4). What does F.pad(x, (1, 2, 0, 0)) pad?
A) 1 row on top, 2 at the bottom  B) 1 column left, 2 right  C) 1 on every side
(answer in the video)

Gotcha: Pads start from the last axis. F.pad(x, (1, 2, 0, 0)) → left 1, right 2: (1, 3, 6); F.pad(x, (0, 0, 1, 2)) → top 1, bottom 2: (1, 6, 3).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/neural-net/pad?tab=animate

F.pad(x, (1, 1, 1, 1), mode='constant')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
F.pad, torch.nn.functional.pad, padding, zero padding, pytorch, convolution, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (1, 4, 4). What does F.pad(x, (1, 2, 0, 0)) pad? A) 1 row on top, 2 at the bottom  B) 1 column left, 2 right  C) 1 on every side Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/pad.jpg
- Video: frontend/public/reels/torch/pad.mp4


---

# PyTorch: permute

## Title (pick one; first = recommended)

1. torch.permute in 60 seconds: why (2,3,4) becomes (4,2,3) #Shorts  (recommended)
2. permute visualized: each entry names an OLD axis #Shorts
3. Why .view() fails after permute #Shorts

## Description

```
How torch.permute works: each entry in dims names the old axis that goes in that new position, so x.permute(2, 0, 1) turns a (2, 3, 4) tensor into (4, 2, 3). Nothing is computed; the result is a non-contiguous view, so use reshape instead of view afterwards.

Quiz: x is (2, 3, 4). What is x.permute(2, 0, 1).shape?
A) (3, 4, 2)  B) (4, 2, 3)  C) (4, 3, 2)  D) an error
(answer in the video)

Gotcha: .view fails after permute. x.permute(2, 0, 1).view(-1) → RuntimeError: not contiguous; x.permute(2, 0, 1).reshape(-1) → works (copies).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/permute?tab=animate

torch.permute(x, (2, 0, 1))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.permute, permute, pytorch, tensor axes, channels first, contiguous, view vs reshape, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3, 4). What is x.permute(2, 0, 1).shape? A) (3, 4, 2)  B) (4, 2, 3)  C) (4, 3, 2)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/permute.jpg
- Video: frontend/public/reels/torch/permute.mp4


---

# PyTorch: pow

## Title (pick one; first = recommended)

1. torch.pow in 60 seconds: why (-4) ** 0.5 is nan #Shorts  (recommended)
2. Squaring a tensor, visualized: torch.pow and the parabola #Shorts
3. torch.pow explained: elementwise powers, same shape #Shorts

## Description

```
How torch.pow works: every element is raised to the same exponent on its own, so a (2, 3) tensor stays (2, 3). Squaring wipes out the sign, and a negative base with a fractional exponent quietly gives nan instead of an error.

Quiz: What is torch.tensor([-4.]) ** 0.5?
A) 2  B) -2  C) nan  D) an error
(answer in the video)

Gotcha: Negative base, half power: nan. torch.tensor([4.]) ** 0.5 → tensor([2.]); torch.tensor([-4.]) ** 0.5 → tensor([nan]), no error.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/pow?tab=animate

torch.pow(x, 2.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.pow, pow, power, elementwise, square, nan, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.tensor([-4.]) ** 0.5? A) 2  B) -2  C) nan  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/pow.jpg
- Video: frontend/public/reels/torch/pow.mp4


---

# PyTorch: prod

## Title (pick one; first = recommended)

1. torch.prod in 60 seconds: multiply along a dimension #Shorts  (recommended)
2. torch.prod visualized: why (2, 3) with dim=1 gives (2,) #Shorts
3. torch.prod underflows to 0! Sum the logs instead #Shorts

## Description

```
How torch.prod works: with dim=1 each row of a (2, 3) tensor multiplies into one number, so [[1, 2, 3], [2, 2, 5]] gives [6, 20] with shape (2,). The multiplied dimension disappears unless you pass keepdim=True, and long products of small numbers underflow to 0, so sum logs instead.

Quiz: x is (2, 3). What shape is torch.prod(x, dim=1)?
A) (3,)  B) (2,)  C) (2, 1)  D) ()
(answer in the video)

Gotcha: Tiny products underflow to 0. p.prod(dim=1) → 200 × 0.01 → 0.0, underflow; p.log().sum(dim=1) → -921.03, stable in log space.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/prod?tab=animate

torch.prod(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.prod, product, reduction, keepdim, underflow, log space, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3). What shape is torch.prod(x, dim=1)? A) (3,)  B) (2,)  C) (2, 1)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/prod.jpg
- Video: frontend/public/reels/torch/prod.mp4


---

# PyTorch: relu

## Title (pick one; first = recommended)

1. ReLU in 60 seconds: what happens to negative numbers? #Shorts  (recommended)
2. F.relu visualized: max(0, x) element by element #Shorts
3. torch ReLU explained: the gate behind every neural net #Shorts

## Description

```
How F.relu works: it returns max(0, x) for every element, so negatives become 0 and positives pass through unchanged. It is elementwise, so a (2, 4) input gives a (2, 4) output. Beware inplace=True, which overwrites x.

Quiz: What does F.relu do to a value of -0.5?
A) Returns 0.5  B) Returns 0  C) Returns -0.5  D) Squashes it to 0.38
(answer in the video)

Gotcha: In place ReLU overwrites x. F.relu(x, inplace=True) → x itself is changed; y = F.relu(x) → a new tensor, x is kept.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/activation/relu?tab=animate

F.relu(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
relu, F.relu, torch.relu, activation function, pytorch, neural networks, deep learning, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does F.relu do to a value of -0.5? A) Returns 0.5  B) Returns 0  C) Returns -0.5  D) Squashes it to 0.38 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/relu.jpg
- Video: frontend/public/reels/torch/relu.mp4


---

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


---

# PyTorch: reshape

## Title (pick one; first = recommended)

1. torch.reshape in 60 seconds: reshape is NOT transpose #Shorts  (recommended)
2. reshape vs transpose: same shape, different order #Shorts
3. How torch.reshape re-reads the same numbers #Shorts

## Description

```
How torch.reshape works: it reads the elements in row-major order and writes them into the new shape, with no arithmetic. A (2, 3) reshaped to (3, 2) keeps the order 0..5, which is different from transposing it.

Quiz: x is (2, 3). How do x.reshape(3, 2) and x.T compare?
A) They are identical  B) Same shape, different order  C) Different shapes
(answer in the video)

Gotcha: reshape keeps order, .T swaps. x.reshape(3, 2) → [[0, 1], [2, 3], [4, 5]]: same order; x.T → [[0, 3], [1, 4], [2, 5]]: rows and columns swap.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/reshape?tab=animate

torch.reshape(x, (3, 2))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.reshape, reshape, view, row-major order, transpose, tensor shapes, -1 in reshape, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3). How do x.reshape(3, 2) and x.T compare? A) They are identical  B) Same shape, different order  C) Different shapes Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/reshape.jpg
- Video: frontend/public/reels/torch/reshape.mp4


---

# PyTorch: roll

## Title (pick one; first = recommended)

1. torch.roll in 60 seconds: a circular shift, visualized #Shorts  (recommended)
2. What is torch.roll([1, 2, 3, 4], -1)? #Shorts
3. torch.roll without dims flattens first! #Shorts

## Description

```
How torch.roll works: every element shifts along a dimension and whatever falls off the end wraps around to the other side, so the shape never changes. Without dims, torch.roll flattens the tensor first, so values leak from one row into the next.

Quiz: What is torch.roll(torch.tensor([1, 2, 3, 4]), -1)?
A) [4, 1, 2, 3]  B) [2, 3, 4, 1]  C) [2, 3, 4, 0]
(answer in the video)

Gotcha: No dims? It flattens first. torch.roll(x, 1, 1) → row 0: [3, 0, 1, 2]; torch.roll(x, 1) → row 0: [7, 0, 1, 2].

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/roll?tab=animate

torch.roll(x, 1, 1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.roll, pytorch roll, circular shift, wrap around, pytorch, tensor shapes, dims, deep learning, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.roll(torch.tensor([1, 2, 3, 4]), -1)? A) [4, 1, 2, 3]  B) [2, 3, 4, 1]  C) [2, 3, 4, 0] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/roll.jpg
- Video: frontend/public/reels/torch/roll.mp4


---

# PyTorch: sigmoid

## Title (pick one; first = recommended)

1. torch.sigmoid in 60 seconds: do the outputs sum to 1? #Shorts  (recommended)
2. Sigmoid visualized: every value squashed into (0, 1) #Shorts
3. Sigmoid vs softmax: the PyTorch trap #Shorts

## Description

```
How torch.sigmoid works: every element goes through 1 / (1 + e^-x) on its own, so 0 becomes 0.5, negatives land below a half and positives above, and a (2, 3) tensor stays (2, 3). Because it is elementwise, sigmoid outputs do not sum to 1; use softmax for a distribution.

Quiz: torch.sigmoid on a row of 4 logits. Do the outputs sum to 1?
A) Yes, always  B) Only if the logits sum to 0  C) No, each value is squashed alone
(answer in the video)

Gotcha: Sigmoid is not softmax. torch.sigmoid(x).sum() → x = [1, 2, 4]: tensor(2.5939); torch.softmax(x, 0).sum() → tensor(1.).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/activation/sigmoid?tab=animate

torch.sigmoid(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.sigmoid, sigmoid, logistic function, activation function, softmax, elementwise, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: torch.sigmoid on a row of 4 logits. Do the outputs sum to 1? A) Yes, always  B) Only if the logits sum to 0  C) No, each value is squashed alone Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/sigmoid.jpg
- Video: frontend/public/reels/torch/sigmoid.mp4


---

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


---

# PyTorch: sort

## Title (pick one; first = recommended)

1. torch.sort in 60 seconds: sorted values AND where they came from #Shorts  (recommended)
2. torch.sort visualized: bars glide into order #Shorts
3. torch.sort returns a pair! values and indices explained #Shorts

## Description

```
How torch.sort works: each row along dim=1 is sorted ascending, and you get two tensors back, the sorted values and the original index of each one. Nothing is added or removed, so a (2, 4) input gives (2, 4) values and (2, 4) int64 indices.

Quiz: With t = [3., 7., 2., 5.] what is torch.sort(t).indices[0]?
A) 0  B) 2  C) 3
(answer in the video)

Gotcha: sort returns a pair. torch.sort(x) + 1 → TypeError: it's a pair; v, i = torch.sort(x) → values and indices.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/indexing/sort?tab=animate

torch.sort(x, dim=1, descending=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.sort, sort, pytorch sort, sorting tensors, indices, argsort, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: With t = [3., 7., 2., 5.] what is torch.sort(t).indices[0]? A) 0  B) 2  C) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/sort.jpg
- Video: frontend/public/reels/torch/sort.mp4


---

# PyTorch: sqrt

## Title (pick one; first = recommended)

1. torch.sqrt in 60 seconds: why sqrt(-9) is nan #Shorts  (recommended)
2. Square roots of a tensor, visualized: torch.sqrt #Shorts
3. torch.sqrt explained: elementwise roots, same shape #Shorts

## Description

```
How torch.sqrt works: every element goes through the square-root curve on its own, so a (2, 3) tensor of 0, 1, 4, 9, 16, 25 becomes 0, 1, 2, 3, 4, 5 and stays (2, 3). A negative input has no real root, and torch quietly returns nan instead of raising an error.

Quiz: What is torch.sqrt(torch.tensor([-9.]))?
A) -3  B) 3  C) nan  D) an error
(answer in the video)

Gotcha: Negative input: nan, no error. torch.sqrt(torch.tensor([9.])) → tensor([3.]); torch.sqrt(torch.tensor([-9.])) → tensor([nan]), no error.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/sqrt?tab=animate

torch.sqrt(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.sqrt, sqrt, square root, elementwise, nan, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is torch.sqrt(torch.tensor([-9.]))? A) -3  B) 3  C) nan  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/sqrt.jpg
- Video: frontend/public/reels/torch/sqrt.mp4


---

# PyTorch: squeeze

## Title (pick one; first = recommended)

1. torch.squeeze in 60 seconds: (1, 3) to (3,) #Shorts  (recommended)
2. torch.squeeze on a non-size-1 axis does nothing, silently #Shorts
3. squeeze() with no dim can eat your batch axis #Shorts

## Description

```
How torch.squeeze works: it removes a size-1 axis without moving any values, so a (1, 3) row becomes a (3,) vector, and the result is a view. Squeezing an axis that isn't size 1 is a silent no-op, and squeeze() with no dim removes every size-1 axis, including a batch of one.

Quiz: x.shape == (2, 3). What does x.squeeze(0) return?
A) an error  B) shape (3,)  C) shape (2, 3), unchanged  D) shape (6,)
(answer in the video)

Gotcha: No dim? Every size-1 axis goes. x.squeeze() → (1, 1, 8, 8) → (8, 8); x.squeeze(0) → (1, 1, 8, 8) → (1, 8, 8).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/squeeze?tab=animate

torch.squeeze(x, 0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.squeeze, squeeze, pytorch squeeze, size-1 axis, remove dimension, batch dimension, tensor shapes, view, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x.shape == (2, 3). What does x.squeeze(0) return? A) an error  B) shape (3,)  C) shape (2, 3), unchanged  D) shape (6,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/squeeze.jpg
- Video: frontend/public/reels/torch/squeeze.mp4


---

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


---

# PyTorch: std

## Title (pick one; first = recommended)

1. torch.std in 60 seconds: why it divides by n - 1 #Shorts  (recommended)
2. Standard deviation, visualized step by step with torch.std #Shorts
3. torch.std vs population std: correction=0 explained #Shorts

## Description

```
How torch.std works: for each row it finds the mean, squares every distance from it, adds the squares, divides by n - 1 and takes the square root, so [[2, 4, 6], [1, 4, 7]] with dim=1 gives [2, 3]. The reduced dim disappears: (2, 3) becomes (2,). Pass correction=0 to divide by n instead.

Quiz: By default, torch.std divides the squared distances by…
A) n  B) n − 1  C) n + 1  D) √n
(answer in the video)

Gotcha: Divide by n? Pass correction=0. x.std(dim=1) → [2, 3]: divides by n - 1; x.std(dim=1, correction=0) → [1.63, 2.45]: divides by n.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/std?tab=animate

torch.std(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.std, standard deviation, pytorch, Bessel's correction, unbiased, correction=0, variance, tensor shapes, statistics, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: By default, torch.std divides the squared distances by… A) n  B) n − 1  C) n + 1  D) √n Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/std.jpg
- Video: frontend/public/reels/torch/std.mp4


---

# PyTorch: sub

## Title (pick one; first = recommended)

1. torch.sub in 60 seconds: broadcasting (3,4) - (4,) #Shorts  (recommended)
2. Subtract a vector from every row: torch.sub visualized #Shorts
3. Why uint8 0 - 1 = 255 in PyTorch #Shorts

## Description

```
How torch.sub works: each output cell is x minus y at the same position, with shapes broadcast from the right. A (3, 4) matrix minus a (4,) vector takes the same vector away from every row and gives (3, 4). Watch out: unsigned 8-bit integers wrap around instead of going negative.

Quiz: x is (5, 3). Which y subtracts one value per column?
A) (5,)  B) (3,)  C) (5, 1)
(answer in the video)

Gotcha: uint8 wraps around. x.to(torch.uint8) - 1 → 0 wraps to 255; x - 1 → int64: 0 gives -1.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/sub?tab=animate

torch.sub(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.sub, subtraction, broadcasting, tensor shapes, uint8 overflow, pytorch, centering data, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x is (5, 3). Which y subtracts one value per column? A) (5,)  B) (3,)  C) (5, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/sub.jpg
- Video: frontend/public/reels/torch/sub.mp4


---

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


---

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


---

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


---

# PyTorch: transpose

## Title (pick one; first = recommended)

1. torch.transpose in 60 seconds: rows become columns #Shorts  (recommended)
2. transpose visualized: x[i, j] moves to out[j, i] #Shorts
3. Why .view() fails after transpose #Shorts

## Description

```
How torch.transpose works: the two chosen dimensions swap, so x[i, j] moves to out[j, i] and a (2, 3) tensor becomes (3, 2). Nothing is computed; the result is a view that shares memory with x and is not contiguous.

Quiz: x = [[0, 1, 2], [3, 4, 5]]. What is the first row of x.T?
A) [0, 1]  B) [0, 3]  C) [0, 1, 2]
(answer in the video)

Gotcha: .view fails after transpose. x.T.view(6) → RuntimeError: not contiguous; x.T.reshape(6) → works (copies).

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/transpose?tab=animate

torch.transpose(x, 0, 1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.transpose, transpose, .T, contiguous, view vs reshape, tensor shapes, strides, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x = [[0, 1, 2], [3, 4, 5]]. What is the first row of x.T? A) [0, 1]  B) [0, 3]  C) [0, 1, 2] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/transpose.jpg
- Video: frontend/public/reels/torch/transpose.mp4


---

# PyTorch: tril

## Title (pick one; first = recommended)

1. torch.tril in 60 seconds: keep the lower triangle #Shorts  (recommended)
2. torch.tril diagonal=-1 visualized: where does the line go? #Shorts
3. The causal mask trick: torch.tril explained #Shorts

## Description

```
How torch.tril works: it keeps every cell with column minus row at most diagonal and sets the rest to 0. The shape never changes, so a (4, 4) input gives a (4, 4) output. A positive diagonal keeps more cells, a negative one keeps fewer, and diagonal=-1 removes the main diagonal too.

Quiz: What happens to the main diagonal in torch.tril(x, diagonal=-1)?
A) It is kept  B) It becomes 0  C) Only it survives
(answer in the video)

Gotcha: Plus keeps more, minus keeps less. torch.tril(ones, diagonal=1) → 13 of 16 cells kept; torch.tril(ones, diagonal=-1) → 6 of 16 cells kept.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/tril?tab=animate

torch.tril(x, diagonal=-1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.tril, tril, lower triangular, causal mask, attention mask, triu, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What happens to the main diagonal in torch.tril(x, diagonal=-1)? A) It is kept  B) It becomes 0  C) Only it survives Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/tril.jpg
- Video: frontend/public/reels/torch/tril.mp4


---

# PyTorch: triu

## Title (pick one; first = recommended)

1. torch.triu in 60 seconds: keep the upper triangle #Shorts  (recommended)
2. torch.triu visualized: the look-ahead mask, cell by cell #Shorts
3. How many cells does triu(x, diagonal=1) keep? #Shorts

## Description

```
How torch.triu works: a cell keeps its value when its column minus its row is at least diagonal, and every other cell becomes 0. The shape never changes, and on a (4, 4) matrix diagonal=1 keeps 3 + 2 + 1 = 6 cells, the classic look-ahead mask.

Quiz: How many cells does torch.triu(x, diagonal=1) keep for a (4, 4) x?
A) 4  B) 6  C) 10  D) 16
(answer in the video)

Gotcha: Positive diagonal keeps less. torch.triu(x) → keeps the diagonal: 10 cells; torch.triu(x, diagonal=1) → strictly above: look-ahead mask.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/triu?tab=animate

torch.triu(x, diagonal=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.triu, triu, upper triangular, look-ahead mask, causal mask, transformer, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: How many cells does torch.triu(x, diagonal=1) keep for a (4, 4) x? A) 4  B) 6  C) 10  D) 16 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/triu.jpg
- Video: frontend/public/reels/torch/triu.mp4


---

# PyTorch: unsqueeze

## Title (pick one; first = recommended)

1. torch.unsqueeze in 60 seconds: (3,) to (3, 1) #Shorts  (recommended)
2. unsqueeze(0) vs unsqueeze(1): row or column? #Shorts
3. Add a size-1 dimension with torch.unsqueeze #Shorts

## Description

```
How torch.unsqueeze works: it inserts a new axis of size one at position dim without changing any values. A (3,) vector becomes a (3, 1) column with dim=1, or a (1, 3) row with dim=0, and it is a view.

Quiz: v has shape (5,). Which line gives shape (5, 1)?
A) v.unsqueeze(0)  B) v.unsqueeze(1)  C) v.reshape(1, 5)
(answer in the video)

Gotcha: dim 0: a row. dim 1: a column. x.unsqueeze(0) → shape (1, 3): a row; x.unsqueeze(1) → shape (3, 1): a column.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/shape/unsqueeze?tab=animate

torch.unsqueeze(x, 1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.unsqueeze, unsqueeze, add dimension, size-1 axis, broadcasting, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: v has shape (5,). Which line gives shape (5, 1)? A) v.unsqueeze(0)  B) v.unsqueeze(1)  C) v.reshape(1, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/unsqueeze.jpg
- Video: frontend/public/reels/torch/unsqueeze.mp4


---

# PyTorch: where

## Title (pick one; first = recommended)

1. torch.where in 60 seconds: an if/else for every element #Shorts  (recommended)
2. torch.where visualized: True takes x, False takes y #Shorts
3. torch.where with one argument returns indices! #Shorts

## Description

```
How torch.where works: where cond is True the result takes the value from x, where it is False from y. cond, x and y broadcast together, lined up from the right, so (2, 4), (2, 4) and (4,) give a (2, 4) result. With only one argument, torch.where returns a tuple of index tensors instead.

Quiz: When c is False, where does a cell of torch.where(c, a, b) come from?
A) a  B) b  C) It becomes 0  D) It becomes nan
(answer in the video)

Gotcha: One argument? You get indices. torch.where(cond, x, y) → values, shape (2, 4); torch.where(cond) → a tuple of index tensors.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/elementwise/where?tab=animate

torch.where(cond, x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.where, pytorch where, conditional selection, boolean mask, broadcasting, tensor shapes, pytorch, nonzero, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: When c is False, where does a cell of torch.where(c, a, b) come from? A) a  B) b  C) It becomes 0  D) It becomes nan Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/where.jpg
- Video: frontend/public/reels/torch/where.mp4


---

# PyTorch: zeros

## Title (pick one; first = recommended)

1. torch.zeros in 60 seconds: the size decides everything #Shorts  (recommended)
2. What dtype is torch.zeros(2, 3)? PyTorch explained #Shorts
3. torch.zeros vs torch.zeros_like: the trap #Shorts

## Description

```
How torch.zeros works: you pass only a size, and every cell of the new tensor is 0. The output shape is exactly the size you pass, so torch.zeros(2, 3) gives a (2, 3) float32 tensor with 6 zeros. To match another tensor, use torch.zeros_like.

Quiz: What is the dtype of torch.zeros(2, 3)?
A) torch.int64  B) torch.float32  C) torch.float64  D) torch.bool
(answer in the video)

Gotcha: Match a tensor? Use zeros_like. torch.zeros(x) → TypeError: pass sizes; torch.zeros_like(x) → same shape, dtype, device.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/zeros?tab=animate

torch.zeros((2, 3))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.zeros, pytorch zeros, zeros_like, tensor creation, float32, dtype, tensor shapes, pytorch tutorial, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What is the dtype of torch.zeros(2, 3)? A) torch.int64  B) torch.float32  C) torch.float64  D) torch.bool Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/zeros.jpg
- Video: frontend/public/reels/torch/zeros.mp4


---

# PyTorch: zeros_like

## Title (pick one; first = recommended)

1. torch.zeros_like in 60 seconds: it copies more than the shape #Shorts  (recommended)
2. zeros_like vs zeros: why your zeros are int64 #Shorts
3. What dtype does torch.zeros_like give? #Shorts

## Description

```
How torch.zeros_like works: it reads only x's shape, dtype and device and ignores its values, so a (2, 3) int64 tensor gives (2, 3) int64 zeros. Writing 0.7 into those zeros stores 0; pass dtype=torch.float32 when you need floats.

Quiz: x = torch.arange(6) (int64). What is the dtype of torch.zeros_like(x)?
A) torch.float32  B) torch.int64  C) torch.float64  D) torch.bool
(answer in the video)

Gotcha: Integer in, integer zeros out. z[0, 0] = 0.7 → z is int64: stores 0; z = z.float() → float32 zeros: 0.7 sticks.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/zeros_like?tab=animate

torch.zeros_like(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.zeros_like, zeros_like, torch.zeros, dtype, tensor creation, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: x = torch.arange(6) (int64). What is the dtype of torch.zeros_like(x)? A) torch.float32  B) torch.int64  C) torch.float64  D) torch.bool Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/zeros_like.jpg
- Video: frontend/public/reels/torch/zeros_like.mp4
