# NumPy: abs

## Title (pick one; first = recommended)

1. np.abs in 60 seconds: negatives flip, positives stay #Shorts  (recommended)
2. numpy abs visualized: the V-shaped function #Shorts
3. np.abs(3 + 4j) is 5.0? numpy abs on complex numbers #Shorts

## Description

```
How np.abs works: every element is replaced by its distance from zero, so negatives flip to positive and everything else is unchanged. It is elementwise, so a (2, 4) array gives a (2, 4) result. For complex numbers it returns the magnitude, so np.abs(3 + 4j) is 5.0.

Quiz: What is np.abs(3 + 4j)?
A) 7.0  B) (3-4j)  C) 5.0  D) (3+4j)
(answer in the video)

Gotcha: Complex? You get the magnitude. np.abs(-3.0) → 3.0, the sign is dropped; np.abs(3 + 4j) → 5.0, the magnitude.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/abs?tab=animate

np.abs(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.abs, numpy abs, np.absolute, absolute value, elementwise, complex magnitude, array shapes, numpy tutorial, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.abs(3 + 4j)? A) 7.0  B) (3-4j)  C) 5.0  D) (3+4j) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/abs.jpg
- Video: frontend/public/reels/numpy/abs.mp4


---

# NumPy: add

## Title (pick one; first = recommended)

1. np.add in 60 seconds: broadcasting (3,4) + (4,) #Shorts  (recommended)
2. Why [1, 2] + [3, 4] is not [4, 6] in Python #Shorts
3. numpy add visualized: the vector is reused for every row #Shorts

## Description

```
How np.add works: it adds two arrays element by element, broadcasting shapes lined up from the right. A (3, 4) array plus a (4,) vector reuses the vector for every row and gives (3, 4). Plain Python lists concatenate with +, so convert them to arrays first.

Quiz: What is [1, 2] + [3, 4] in plain Python?
A) [4, 6]  B) [1, 2, 3, 4]  C) array([4, 6])  D) a TypeError
(answer in the video)

Gotcha: Lists concatenate, arrays add. [1, 2] + [3, 4] → [1, 2, 3, 4]: glued; np.add([1, 2], [3, 4]) → array([4, 6]).

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/add?tab=animate

np.add(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.add, numpy add, broadcasting, numpy, python lists, array addition, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is [1, 2] + [3, 4] in plain Python? A) [4, 6]  B) [1, 2, 3, 4]  C) array([4, 6])  D) a TypeError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/add.jpg
- Video: frontend/public/reels/numpy/add.mp4


---

# NumPy: any

## Title (pick one; first = recommended)

1. np.any in 60 seconds: one True is enough #Shorts  (recommended)
2. numpy.any along an axis, visualized #Shorts
3. Why Python's any() fails on a NumPy array #Shorts

## Description

```
How np.any works: along the chosen axis it ORs the values together, so one True is enough. np.any(x, axis=1) on a (3, 4) boolean array gives one flag per row, shape (3,). Python's built-in any raises a ValueError on 2-D arrays.

Quiz: x is (3, 4). What shape is np.any(x, axis=1)?
A) (4,)  B) (3,)  C) ()  D) (3, 1)
(answer in the video)

Gotcha: Built-in any(x) raises ValueError. any(x) → ValueError: ambiguous; np.any(x, axis=1) → [True, False, True].

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/any?tab=animate

np.any(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.any, numpy any, numpy.any, logical or, reduction, boolean mask, axis, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). What shape is np.any(x, axis=1)? A) (4,)  B) (3,)  C) ()  D) (3, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/any.jpg
- Video: frontend/public/reels/numpy/any.mp4


---

# NumPy: arange

## Title (pick one; first = recommended)

1. np.arange in 60 seconds: why 10 is never included #Shorts  (recommended)
2. numpy.arange visualized: hop by step, stop before stop #Shorts
3. np.arange(0, 10, 2): does it include 10? #Shorts

## Description

```
How np.arange works: start at start, add step again and again, and stop before reaching stop, so np.arange(0, 10, 2) gives [0 2 4 6 8] with shape (5,). The result is always 1-D, and fractional steps can let rounding sneak the end point in, so use np.linspace for an exact count.

Quiz: What does np.arange(0, 10, 2) return?
A) [0 2 4 6 8 10]  B) [0 2 4 6 8]  C) [2 4 6 8 10]
(answer in the video)

Gotcha: Float steps can include the end. np.arange(0.1, 0.4, 0.1) → [0.1 0.2 0.3 0.4]: stop sneaks in; np.linspace(0.1, 0.3, 3) → exactly [0.1 0.2 0.3].

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/arange?tab=animate

np.arange(0, 10, 2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.arange, numpy arange, numpy.arange, range, linspace, array creation, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.arange(0, 10, 2) return? A) [0 2 4 6 8 10]  B) [0 2 4 6 8]  C) [2 4 6 8 10] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/arange.jpg
- Video: frontend/public/reels/numpy/arange.mp4


---

# NumPy: argmax

## Title (pick one; first = recommended)

1. np.argmax in 60 seconds: the position, not the value #Shorts  (recommended)
2. numpy argmax visualized: what shape does axis=1 give? #Shorts
3. np.argmax ties: the first one wins #Shorts

## Description

```
How np.argmax works: along axis=1 each row keeps the index of its largest value, so a (2, 4) array gives (2,) integer positions. With no axis you get one flat index, and on a tie the first occurrence wins.

Quiz: For a (2, 4) x, what shape is np.argmax(x, axis=1)?
A) (2,)  B) (4,)  C) (2, 1)  D) ()
(answer in the video)

Gotcha: Ties: the first one wins. np.argmax([4, 9, 9, 1]) → 1: the first 9 wins.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/argmax?tab=animate

np.argmax(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.argmax, numpy argmax, numpy.argmax, argmax, max vs argmax, reduction, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: For a (2, 4) x, what shape is np.argmax(x, axis=1)? A) (2,)  B) (4,)  C) (2, 1)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/argmax.jpg
- Video: frontend/public/reels/numpy/argmax.mp4


---

# NumPy: argmin

## Title (pick one; first = recommended)

1. np.argmin in 60 seconds: the position of the smallest value #Shorts  (recommended)
2. numpy.argmin visualized: positions, not values #Shorts
3. np.argmin with no axis returns a flat index! #Shorts

## Description

```
How np.argmin works: along axis=1 each row gives the column of its smallest value, so a (2, 4) array becomes (2,) int64 positions. Without an axis it returns one index into the flattened array, which np.unravel_index turns back into (row, col); ties go to the first occurrence.

Quiz: What does np.argmin([4., 1., 7., 1.]) return?
A) 1.0  B) 1  C) 3  D) [1, 3]
(answer in the video)

Gotcha: No axis? One flat index. np.argmin(x) → 7: an index into the flat array; np.argmin(x, axis=1) → [1, 3]: one per row.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/argmin?tab=animate

np.argmin(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.argmin, numpy argmin, numpy.argmin, argmin vs min, unravel_index, reduction, indices, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.argmin([4., 1., 7., 1.]) return? A) 1.0  B) 1  C) 3  D) [1, 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/argmin.jpg
- Video: frontend/public/reels/numpy/argmin.mp4


---

# NumPy: argsort

## Title (pick one; first = recommended)

1. np.argsort in 60 seconds: positions, not values #Shorts  (recommended)
2. numpy.argsort visualized: the order that sorts each row #Shorts
3. What is np.argsort([4, 1, 3])? Not what you think #Shorts

## Description

```
How np.argsort works: it returns the positions that would sort each row, not the sorted values, so [4, 1, 3] gives [1, 2, 0]. The output keeps the input's shape, (2, 3) stays (2, 3), but holds integers; apply it to every row with np.take_along_axis.

Quiz: What is np.argsort([4, 1, 3])?
A) [1, 3, 4]  B) [1, 2, 0]  C) [2, 0, 1]
(answer in the video)

Gotcha: Apply it with take_along_axis. x[idx] → indices read as rows: error; np.take_along_axis(x, idx, axis=1) → each row sorted.

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/argsort?tab=animate

np.argsort(x, axis=-1, kind='stable')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.argsort, numpy argsort, numpy.argsort, sorting, take_along_axis, indices, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.argsort([4, 1, 3])? A) [1, 3, 4]  B) [1, 2, 0]  C) [2, 0, 1] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/argsort.jpg
- Video: frontend/public/reels/numpy/argsort.mp4


---

# NumPy: argwhere

## Title (pick one; first = recommended)

1. np.argwhere in 60 seconds: one row per non-zero #Shorts  (recommended)
2. What shape does np.argwhere return? (hits, axes) #Shorts
3. np.argwhere vs np.nonzero, visualized #Shorts

## Description

```
How np.argwhere works: it walks the array in row-major order and writes down the coordinates of every non-zero entry, one row per hit. The result has shape (number of non-zeros, number of axes), so a (2, 3) array with 3 non-zeros gives (3, 2). To index x, use np.nonzero instead.

Quiz: x is (3, 4) with 5 non-zeros. Shape of np.argwhere(x)?
A) (5,)  B) (2, 5)  C) (5, 2)  D) (3, 4)
(answer in the video)

Gotcha: Don't index x with it. x[np.argwhere(x)] → IndexError: pairs read as rows; x[np.nonzero(x)] → [3, 5, 7].

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/argwhere?tab=animate

np.argwhere(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.argwhere, numpy argwhere, np.nonzero, indices, coordinates, boolean mask, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4) with 5 non-zeros. Shape of np.argwhere(x)? A) (5,)  B) (2, 5)  C) (5, 2)  D) (3, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/argwhere.jpg
- Video: frontend/public/reels/numpy/argwhere.mp4


---

# NumPy: broadcast_to

## Title (pick one; first = recommended)

1. np.broadcast_to in 60 seconds: (3, 1) to (3, 4) #Shorts  (recommended)
2. Broadcasting, made visible: np.broadcast_to explained #Shorts
3. Why can't (3,) broadcast to (3, 4)? np.broadcast_to #Shorts

## Description

```
How np.broadcast_to works: shapes line up from the right, and every size-1 axis is stretched by reusing the same memory, so a (3, 1) column becomes a (3, 4) view with nothing copied. The result is read-only; call .copy() to edit it.

Quiz: v.shape == (3,). Which np.broadcast_to(v, shape) works?
A) (3, 1)  B) (3, 4)  C) (4, 3)
(answer in the video)

Gotcha: Read-only view: copy to edit. b[0, 0] = 5 → ValueError: read-only; b = b.copy() → writable (3, 4) array.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/broadcast_to?tab=animate

np.broadcast_to(x, (3, 4))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.broadcast_to, numpy broadcast_to, broadcasting, read-only view, strides, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: v.shape == (3,). Which np.broadcast_to(v, shape) works? A) (3, 1)  B) (3, 4)  C) (4, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/broadcast_to.jpg
- Video: frontend/public/reels/numpy/broadcast_to.mp4


---

# NumPy: clip

## Title (pick one; first = recommended)

1. np.clip in 60 seconds: a floor and a ceiling for every value #Shorts  (recommended)
2. numpy.clip visualized: values outside the range go flat #Shorts
3. What is np.clip([1, 5, 9], 8, 2)? No error! #Shorts

## Description

```
How np.clip works: values below a_min are raised to a_min, values above a_max are lowered to a_max, and everything in between passes through, so the shape never changes: (3, 4) stays (3, 4). NumPy never checks the bounds are ordered, so np.clip([1, 5, 9], 8, 2) quietly gives [2, 2, 2].

Quiz: What is np.clip([1, 5, 9], 8, 2)?
A) [8, 8, 8]  B) [2, 2, 2]  C) [1, 5, 9]  D) an error
(answer in the video)

Gotcha: Swapped bounds? No error. np.clip(x, 2, 8) → floor 2, ceiling 8; np.clip(x, 8, 2) → every value becomes 2.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/clip?tab=animate

np.clip(x, 2.0, 8.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.clip, numpy clip, numpy.clip, clamp, a_min, a_max, elementwise, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.clip([1, 5, 9], 8, 2)? A) [8, 8, 8]  B) [2, 2, 2]  C) [1, 5, 9]  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/clip.jpg
- Video: frontend/public/reels/numpy/clip.mp4


---

# NumPy: concatenate

## Title (pick one; first = recommended)

1. np.concatenate in 60 seconds: sizes add along the axis #Shorts  (recommended)
2. np.concatenate visualized: (2,3) + (2,3) = (4,3) #Shorts
3. The np.concatenate(a, b) TypeError trap #Shorts

## Description

```
How np.concatenate works: arrays are joined end to end along an existing axis, so the sizes along that axis add and every other size must match. Two (2, 3) arrays joined along axis 0 give (4, 3); along axis 1 they give (2, 6). The arrays must be passed as a list or tuple.

Quiz: Two (2, 3) arrays: what is the shape of np.concatenate([a, b], axis=0)?
A) (2, 2, 3)  B) (4, 3)  C) (2, 6)  D) (4, 6)
(answer in the video)

Gotcha: Wrap the arrays in a list. np.concatenate(a, b) → TypeError: b is taken as axis; np.concatenate([a, b]) → shape (4, 3).

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/concatenate?tab=animate

np.concatenate([a, b], axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.concatenate, numpy concatenate, join arrays, np.stack, axis, array shapes, numpy, python, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Two (2, 3) arrays: what is the shape of np.concatenate([a, b], axis=0)? A) (2, 2, 3)  B) (4, 3)  C) (2, 6)  D) (4, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/concatenate.jpg
- Video: frontend/public/reels/numpy/concatenate.mp4


---

# NumPy: cos

## Title (pick one; first = recommended)

1. np.cos(180) is not -1? NumPy cosine in 60 seconds #Shorts  (recommended)
2. numpy.cos visualized: every angle rides the wave #Shorts
3. Radians vs degrees: the np.cos trap #Shorts

## Description

```
How np.cos works: every element is read as an angle in radians and mapped onto the cosine wave, so a (2, 4) array stays (2, 4) and every output lies between -1 and 1. Pass degrees by mistake and np.cos(180) gives about -0.598; convert with np.deg2rad to get -1.

Quiz: What is np.cos(180)?
A) -1.0  B) 1.0  C) 0.0  D) about -0.598
(answer in the video)

Gotcha: Radians, not degrees. np.cos(180) → -0.598: 180 radians; np.cos(np.deg2rad(180)) → -1.0.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/cos?tab=animate

np.cos(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.cos, numpy cos, numpy.cos, cosine, radians, deg2rad, elementwise, trigonometry, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.cos(180)? A) -1.0  B) 1.0  C) 0.0  D) about -0.598 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/cos.jpg
- Video: frontend/public/reels/numpy/cos.mp4


---

# NumPy: cumprod

## Title (pick one; first = recommended)

1. np.cumprod in 60 seconds: a running product, visualized #Shorts  (recommended)
2. numpy cumprod: factorials and powers of two in one call #Shorts
3. np.cumprod without axis flattens your array! #Shorts

## Description

```
How np.cumprod works: it walks along an axis keeping a running product, so each output is the product of everything up to that position. The output keeps the input's shape, (2, 4) in, (2, 4) out, unless you omit axis, which flattens the array first.

Quiz: x is (2, 4). What shape is np.cumprod(x, axis=1)?
A) (2,)  B) (2, 4)  C) (8,)  D) (4,)
(answer in the video)

Gotcha: No axis? It flattens first. np.cumprod(x) → flattened, shape (8,); np.cumprod(x, axis=1) → per row, shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/cumprod?tab=animate

np.cumprod(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.cumprod, numpy cumprod, cumulative product, running product, factorial, numpy axis, array shapes, numpy tutorial, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 4). What shape is np.cumprod(x, axis=1)? A) (2,)  B) (2, 4)  C) (8,)  D) (4,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/cumprod.jpg
- Video: frontend/public/reels/numpy/cumprod.mp4


---

# NumPy: cumsum

## Title (pick one; first = recommended)

1. np.cumsum in 60 seconds: a running total, visualized #Shorts  (recommended)
2. np.cumsum keeps the shape: (2, 4) in, (2, 4) out #Shorts
3. np.cumsum without axis flattens your array! #Shorts

## Description

```
How np.cumsum works: it walks along an axis keeping a running total, so each output is the sum of everything up to that position. Nothing collapses, so a (2, 4) array gives a (2, 4) result and the last column is each row's sum. Leave out axis and NumPy flattens first, giving shape (8,).

Quiz: x.shape == (2, 4). What is np.cumsum(x).shape (no axis)?
A) (2, 4)  B) (8,)  C) ()  D) (4,)
(answer in the video)

Gotcha: No axis? It flattens first. np.cumsum(x) → flattened: shape (8,); np.cumsum(x, axis=1) → per row: shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/cumsum?tab=animate

np.cumsum(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.cumsum, numpy cumsum, cumulative sum, running total, prefix sum, numpy, array shapes, python, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x.shape == (2, 4). What is np.cumsum(x).shape (no axis)? A) (2, 4)  B) (8,)  C) ()  D) (4,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/cumsum.jpg
- Video: frontend/public/reels/numpy/cumsum.mp4


---

# NumPy: det

## Title (pick one; first = recommended)

1. np.linalg.det in 60 seconds: ad minus bc, visualized #Shorts  (recommended)
2. Why np.linalg.det prints 10.000000000000002 #Shorts
3. What shape does a determinant have? NumPy det explained #Shorts

## Description

```
How np.linalg.det works: the whole square matrix feeds one number, and for a 2 x 2 it is ad - bc, so [[4, 7], [2, 6]] gives 10, the factor by which the unit square's area grows. One (2, 2) matrix gives a scalar of shape (), and because the result is computed in floating point you should compare it with np.isclose, not == 0.

Quiz: x is (2, 2). What is np.linalg.det(x).shape?
A) (2, 2)  B) (2,)  C) ()  D) (1, 1)
(answer in the video)

Gotcha: Float noise: not exactly 10. np.linalg.det(x) → 10.000000000000002; np.linalg.det(x) == 0 → fragile singularity test.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/det?tab=animate

np.linalg.det(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.linalg.det, numpy determinant, determinant, linear algebra, singular matrix, floating point, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 2). What is np.linalg.det(x).shape? A) (2, 2)  B) (2,)  C) ()  D) (1, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/det.jpg
- Video: frontend/public/reels/numpy/det.mp4


---

# NumPy: diag

## Title (pick one; first = recommended)

1. np.diag in 60 seconds: build or read a diagonal #Shorts  (recommended)
2. np.diag visualized: (3,) in, (3, 3) out #Shorts
3. np.diag does two opposite things! #Shorts

## Description

```
How np.diag works: a 1-D input of length n is laid down the diagonal of an n by n zero matrix, so [1, 2, 3] gives a (3, 3) matrix. A 2-D input goes the other way and reads its diagonal out as a 1-D array, so np.diag(np.diag(A)) does not give back A.

Quiz: What is the shape of np.diag([1, 2, 3])?
A) (3,)  B) (1, 3)  C) (3, 3)
(answer in the video)

Gotcha: 2-D in? It reads the diagonal. np.diag([1, 2, 3]) → builds a (3, 3) matrix; np.diag(A) → reads A's diagonal, (3,).

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/diag?tab=animate

np.diag(x, k=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.diag, numpy diag, diagonal matrix, matrix diagonal, numpy, array shapes, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is the shape of np.diag([1, 2, 3])? A) (3,)  B) (1, 3)  C) (3, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/diag.jpg
- Video: frontend/public/reels/numpy/diag.mp4


---

# NumPy: diff

## Title (pick one; first = recommended)

1. np.diff in 60 seconds: values become steps, (2, 5) to (2, 4) #Shorts  (recommended)
2. np.diff of [3, 7, 4]? Next minus current #Shorts
3. numpy.diff and the uint8 wrap-around trap #Shorts

## Description

```
How np.diff works: each output is the next value minus the current one along the last axis by default, so five values give four steps and a (2, 5) array becomes (2, 4). Watch out for unsigned integers: np.diff of uint8 [5, 3] wraps around to [254].

Quiz: What is np.diff(np.array([3, 7, 4]))?
A) [4, -3]  B) [-4, 3]  C) [3, 4, -3]
(answer in the video)

Gotcha: Unsigned ints wrap around. np.diff(np.uint8([5, 3])) → [254]: wraps around; np.diff(np.int64([5, 3])) → [-2].

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/diff?tab=animate

np.diff(x, n=1, axis=-1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.diff, numpy diff, numpy.diff, differences, discrete derivative, cumsum, array shapes, uint8 overflow, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.diff(np.array([3, 7, 4]))? A) [4, -3]  B) [-4, 3]  C) [3, 4, -3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/diff.jpg
- Video: frontend/public/reels/numpy/diff.mp4


---

# NumPy: divide

## Title (pick one; first = recommended)

1. np.divide in 60 seconds: broadcasting division, visualized #Shorts  (recommended)
2. (3, 4) / (3, 1) = ? numpy divide explained #Shorts
3. Divide by zero in NumPy? No error, just inf and nan #Shorts

## Description

```
How np.divide works: each cell of x is divided by the matching cell of y, with broadcasting, so a (3, 1) column divides every row by its own number and gives a (3, 4) result. It is always true division returning floats, and dividing by zero gives inf or nan with only a warning.

Quiz: x is (3, 4), y is (3, 1). What shape is np.divide(x, y)?
A) (3, 4)  B) (3, 1)  C) (3, 3)  D) an error
(answer in the video)

Gotcha: Divide by zero? Just a warning. np.array([1., 0.]) / 0 → [inf, nan] + a warning; np.isfinite(out) → check before you trust it.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/divide?tab=animate

np.divide(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.divide, numpy divide, numpy.divide, true division, broadcasting, divide by zero, inf nan, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4), y is (3, 1). What shape is np.divide(x, y)? A) (3, 4)  B) (3, 1)  C) (3, 3)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/divide.jpg
- Video: frontend/public/reels/numpy/divide.mp4


---

# NumPy: dot

## Title (pick one; first = recommended)

1. np.dot in 60 seconds: multiply pairwise, then add #Shorts  (recommended)
2. np.dot is not batched matmul: (2,3,4) dot (2,4,3) is 4-D #Shorts
3. What does np.dot return for two vectors? #Shorts

## Description

```
How np.dot works on two vectors: it multiplies them pair by pair and adds the products into a single scalar, so [0, 1, 2, 3] dot four ones is 6.0 with shape (). For stacks of matrices np.dot pairs every matrix with every other, giving (2, 3, 2, 3); use @ for batched matmul.

Quiz: What does np.dot([0, 1, 2, 3], [1, 1, 1, 1]) return?
A) [0, 1, 2, 3]  B) 6.0, a scalar  C) [6.0]
(answer in the video)

Gotcha: np.dot is not batched matmul. np.dot(A, B) → (2,3,4), (2,4,3) → (2,3,2,3); A @ B → (2, 3, 3): batched.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/dot?tab=animate

np.dot(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.dot, numpy dot, dot product, numpy, matmul, @ operator, linear algebra, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.dot([0, 1, 2, 3], [1, 1, 1, 1]) return? A) [0, 1, 2, 3]  B) 6.0, a scalar  C) [6.0] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/dot.jpg
- Video: frontend/public/reels/numpy/dot.mp4


---

# NumPy: einsum

## Title (pick one; first = recommended)

1. np.einsum in 60 seconds: which letters get summed? #Shorts  (recommended)
2. numpy einsum 'ij,jk→ik' visualized: matmul with letters #Shorts
3. What shape does np.einsum('ij,jk→ik') give? #Shorts

## Description

```
How np.einsum works: every letter names an axis, letters after the arrow survive in order, and letters that appear only on the left are summed away. 'ij,jk→ik' with (2, 3) and (3, 2) arrays is a matrix product with shape (2, 2). The subscripts string must come first.

Quiz: a is (2, 3), b is (3, 2). Shape of np.einsum('ij,jk→ik', a, b)?
A) (2, 3)  B) (2, 2)  C) (3, 3)  D) (2, 3, 2)
(answer in the video)

Gotcha: The subscripts string comes first. np.einsum(a, b, 'ij,jk→ik') → TypeError; np.einsum('ij,jk→ik', a, b) → shape (2, 2).

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/einsum?tab=animate

np.einsum('ij,jk→ik', a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.einsum, numpy einsum, einstein summation, numpy, matrix multiplication, array shapes, subscripts, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a is (2, 3), b is (3, 2). Shape of np.einsum('ij,jk→ik', a, b)? A) (2, 3)  B) (2, 2)  C) (3, 3)  D) (2, 3, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/einsum.jpg
- Video: frontend/public/reels/numpy/einsum.mp4


---

# NumPy: exp

## Title (pick one; first = recommended)

1. np.exp in 60 seconds: what is e to the minus one? #Shorts  (recommended)
2. numpy.exp visualized: negatives in, small positives out #Shorts
3. Why np.exp(710.) is inf: the softmax overflow trap #Shorts

## Description

```
How np.exp works: every element goes through the curve e^x on its own, so a (2, 3) array stays (2, 3). Zero becomes exactly 1, negative inputs land between 0 and 1, and in float64 the output overflows to inf just past 709.

Quiz: What is np.exp(-1)?
A) -2.718  B) 0.368  C) -0.368  D) 0.0
(answer in the video)

Gotcha: Big inputs overflow to inf. np.exp(709.) → 8.218e+307; np.exp(710.) → inf, RuntimeWarning.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/exp?tab=animate

np.exp(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.exp, numpy exp, numpy.exp, exponential, elementwise, softmax, overflow, float64, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.exp(-1)? A) -2.718  B) 0.368  C) -0.368  D) 0.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/exp.jpg
- Video: frontend/public/reels/numpy/exp.mp4


---

# NumPy: expand_dims

## Title (pick one; first = recommended)

1. np.expand_dims in 60 seconds: (4,) to (1, 4) #Shorts  (recommended)
2. expand_dims axis 0 vs axis 1: row or column? #Shorts
3. np.newaxis vs np.expand_dims explained #Shorts

## Description

```
How np.expand_dims works: it inserts a new axis of size one at position axis without changing any values. A (4,) vector becomes a (1, 4) row with axis=0 or a (4, 1) column with axis=1, the same as x[np.newaxis, :] and x[:, np.newaxis], and the result is a view.

Quiz: x has shape (4,). What is np.expand_dims(x, 1).shape?
A) (1, 4)  B) (4, 1)  C) (4,)
(answer in the video)

Gotcha: np.newaxis does the same. x[np.newaxis, :] → shape (1, 4), like axis 0; x[:, np.newaxis] → shape (4, 1), like axis 1.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/expand_dims?tab=animate

np.expand_dims(x, 0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.expand_dims, expand_dims, np.newaxis, numpy, add dimension, broadcasting, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (4,). What is np.expand_dims(x, 1).shape? A) (1, 4)  B) (4, 1)  C) (4,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/expand_dims.jpg
- Video: frontend/public/reels/numpy/expand_dims.mp4


---

# NumPy: extract

## Title (pick one; first = recommended)

1. np.extract in 60 seconds: why a (2, 3) mask gives a 1-D array #Shorts  (recommended)
2. numpy.extract visualized: boolean masks, row by row #Shorts
3. np.extract vs np.where: lose the shape or keep it? #Shorts

## Description

```
How np.extract works: the True cells of a mask let the matching values of x through, read in row-major order into a flat 1-D array, exactly like x[cond]. A (2, 3) mask with 3 Trues gives shape (3,); to keep the (2, 3) shape use np.where(cond, x, 0).

Quiz: x is (2, 3) and cond has 3 Trues. What shape is np.extract(cond, x)?
A) (2, 3)  B) (3,)  C) (1, 3)  D) (3, 1)
(answer in the video)

Gotcha: Need the shape? Use np.where. np.extract(cond, x) → flat, shape (3,); np.where(cond, x, 0) → keeps shape (2, 3).

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/extract?tab=animate

np.extract(cond, x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.extract, numpy extract, boolean mask, boolean indexing, np.where, row-major order, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3) and cond has 3 Trues. What shape is np.extract(cond, x)? A) (2, 3)  B) (3,)  C) (1, 3)  D) (3, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/extract.jpg
- Video: frontend/public/reels/numpy/extract.mp4


---

# NumPy: eye

## Title (pick one; first = recommended)

1. np.eye in 60 seconds: the identity matrix, visualized #Shorts  (recommended)
2. What shape is np.eye(3, 1)? It's not what you think #Shorts
3. numpy.eye explained: ones where row equals column #Shorts

## Description

```
How np.eye works: it builds an N by N grid of zeros and puts a 1.0 wherever the row equals the column, so np.eye(3) is a (3, 3) float64 identity with three ones. The second positional argument is the column count, so np.eye(3, 1) is a (3, 1) column; shift the diagonal with k=1 instead.

Quiz: What is the shape of np.eye(3, 1)?
A) (3, 3), shifted  B) (3, 1)  C) (1, 3)  D) (4, 4)
(answer in the video)

Gotcha: Second argument means columns. np.eye(3, 1) → shape (3, 1): a column; np.eye(3, k=1) → (3, 3), diagonal shifted up.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/eye?tab=animate

np.eye(3)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.eye, numpy eye, identity matrix, diagonal, numpy, array creation, array shapes, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is the shape of np.eye(3, 1)? A) (3, 3), shifted  B) (3, 1)  C) (1, 3)  D) (4, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/eye.jpg
- Video: frontend/public/reels/numpy/eye.mp4


---

# NumPy: flip

## Title (pick one; first = recommended)

1. np.flip in 60 seconds: axis=1 mirrors every row #Shorts  (recommended)
2. numpy.flip visualized: axis 0 vs axis 1 vs no axis #Shorts
3. What is np.flip(x, axis=1)[0]? numpy flip explained #Shorts

## Description

```
How np.flip works: it reverses the order of elements along an axis, so axis=1 reads every row right to left and axis=0 turns the rows upside down. The shape never changes, (3, 4) stays (3, 4), and NumPy returns a view rather than a copy. With no axis, every axis is flipped at once.

Quiz: If x = np.arange(12).reshape(3, 4), what is np.flip(x, axis=1)[0]?
A) [0 1 2 3]  B) [3 2 1 0]  C) [8 9 10 11]  D) [11 10 9 8]
(answer in the video)

Gotcha: No axis flips every axis. np.flip(x) → flips both axes: a 180° turn; np.flip(x, axis=1) → mirrors each row.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/flip?tab=animate

np.flip(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.flip, numpy flip, numpy.flip, reverse array, axis, fliplr, flipud, array view, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: If x = np.arange(12).reshape(3, 4), what is np.flip(x, axis=1)[0]? A) [0 1 2 3]  B) [3 2 1 0]  C) [8 9 10 11]  D) [11 10 9 8] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/flip.jpg
- Video: frontend/public/reels/numpy/flip.mp4


---

# NumPy: floor

## Title (pick one; first = recommended)

1. np.floor in 60 seconds: why floor(-2.7) is -3 #Shorts  (recommended)
2. np.floor vs np.trunc: negative numbers explained #Shorts
3. numpy floor visualized: rounding down, elementwise #Shorts

## Description

```
How np.floor works: every element rounds down to the nearest whole number below it, so -1.5 becomes -2 and 1.5 becomes 1. The shape is unchanged, (2, 4) to (2, 4), and float input stays float64. Unlike np.trunc or astype(int), floor moves negatives away from zero.

Quiz: What is np.floor(-2.7)?
A) -2.0  B) -3.0  C) -2
(answer in the video)

Gotcha: floor is not trunc. np.trunc(-2.7) → -2.0, towards zero; np.floor(-2.7) → -3.0, always down.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/floor?tab=animate

np.floor(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.floor, numpy floor, floor vs trunc, rounding, elementwise, negative numbers, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.floor(-2.7)? A) -2.0  B) -3.0  C) -2 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/floor.jpg
- Video: frontend/public/reels/numpy/floor.mp4


---

# NumPy: full

## Title (pick one; first = recommended)

1. np.full in 60 seconds: fill any shape with one value #Shorts  (recommended)
2. np.full((2, 2), 7) is int64, not float! #Shorts
3. numpy.full visualized: shape first, value second #Shorts

## Description

```
How np.full works: it builds a new array of exactly the shape you pass, with every cell set to the fill value, so np.full((2, 3), 7.0) is six sevens. The dtype follows the fill value, so an integer 7 gives int64, and the shape must come before the value.

Quiz: What is the dtype of np.full((2, 2), 7)?
A) float64  B) int64  C) float32  D) object
(answer in the video)

Gotcha: Shape first, value second. np.full(-np.inf, (2, 2)) → TypeError; np.full((2, 2), -np.inf) → a (2, 2) mask of -inf.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/full?tab=animate

np.full((2, 3), 7.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.full, numpy full, numpy.full, array creation, fill value, dtype, int64, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is the dtype of np.full((2, 2), 7)? A) float64  B) int64  C) float32  D) object Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/full.jpg
- Video: frontend/public/reels/numpy/full.mp4


---

# NumPy: full_like

## Title (pick one; first = recommended)

1. np.full_like in 60 seconds: why 2.7 becomes 2 #Shorts  (recommended)
2. numpy.full_like visualized: same shape, same dtype, one value #Shorts
3. What is np.full_like(np.arange(3), 2.7)? The dtype trap #Shorts

## Description

```
How np.full_like works: it copies only x's shape and dtype, ignores its values, and fills every cell with the fill value, so a (2, 3) array gives a (2, 3) array of sevens. Because the dtype is copied, an int64 x truncates 2.7 to 2; pass dtype=float to keep the fraction.

Quiz: x = np.arange(3) (int64). What is np.full_like(x, 2.7)?
A) [2.7 2.7 2.7]  B) [2 2 2]  C) [3 3 3]  D) an error
(answer in the video)

Gotcha: Int x truncates the fill. np.full_like(int_x, 2.7) → all 2: still int64; np.full_like(int_x, 2.7, dtype=float) → all 2.7.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/full_like?tab=animate

np.full_like(x, 7.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.full_like, numpy full_like, np.full, dtype, int64, truncation, array creation, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(3) (int64). What is np.full_like(x, 2.7)? A) [2.7 2.7 2.7]  B) [2 2 2]  C) [3 3 3]  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/full_like.jpg
- Video: frontend/public/reels/numpy/full_like.mp4


---

# NumPy: greater

## Title (pick one; first = recommended)

1. np.greater in 60 seconds: how many values are › 5? #Shorts  (recommended)
2. NumPy boolean masks visualized: x › 5 #Shorts
3. Why 2 ‹ x ‹ 8 fails on NumPy arrays #Shorts

## Description

```
How np.greater works: every element is compared with the threshold and the result is a boolean mask of the same shape. The comparison is strict, so 5 › 5 is False, and np.sum of the mask counts the Trues. Chained comparisons like 2 ‹ x ‹ 8 raise a ValueError; write (x › 2) & (x ‹ 8).

Quiz: x = np.arange(12).reshape(3, 4). What is np.sum(x › 5)?
A) 5  B) 6  C) 7  D) 51
(answer in the video)

Gotcha: No chained comparisons on arrays. 2 ‹ x ‹ 8 → ValueError: ambiguous; (x › 2) & (x ‹ 8) → a mask with 5 Trues.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/greater?tab=animate

np.greater(x, 5.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.greater, numpy greater, boolean mask, comparison, numpy, bool dtype, array shapes, ValueError, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(12).reshape(3, 4). What is np.sum(x › 5)? A) 5  B) 6  C) 7  D) 51 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/greater.jpg
- Video: frontend/public/reels/numpy/greater.mp4


---

# NumPy: hstack

## Title (pick one; first = recommended)

1. np.hstack in 60 seconds: (2,3) + (2,2) = (2,5) #Shorts  (recommended)
2. np.hstack on vectors gives (6,), not (3, 2)! #Shorts
3. numpy.hstack visualized: b goes to the right of a #Shorts

## Description

```
How np.hstack works: for 2-D arrays it puts b's columns to the right of a, so column counts add and row counts must match: (2, 3) and (2, 2) give (2, 5). On 1-D vectors it joins them end to end; use np.column_stack to pair them as columns.

Quiz: a and b are both (3,). What is np.hstack([a, b]).shape?
A) (3, 2)  B) (2, 3)  C) (6,)  D) (1, 6)
(answer in the video)

Gotcha: Vectors join end to end. np.hstack([x, y]) → (3,) + (3,) → (6,); np.column_stack([x, y]) → (3, 2): two columns.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/hstack?tab=animate

np.hstack([a, b])

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.hstack, numpy hstack, np.concatenate, np.column_stack, stack arrays, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a and b are both (3,). What is np.hstack([a, b]).shape? A) (3, 2)  B) (2, 3)  C) (6,)  D) (1, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/hstack.jpg
- Video: frontend/public/reels/numpy/hstack.mp4


---

# NumPy: inner

## Title (pick one; first = recommended)

1. np.inner in 60 seconds: rows dotted with rows #Shorts  (recommended)
2. np.inner vs @: why inner is a @ b.T #Shorts
3. What shape is np.inner of (2, 3) and (4, 3)? #Shorts

## Description

```
How np.inner works: it sums products over the last axis of both arrays, so for matrices every row of a is dotted with every row of b. The last axes must match and are summed away, so (2, 3) inner (4, 3) gives (2, 4), the same as a @ b.T.

Quiz: a is (2, 3), b is (4, 3). What shape is np.inner(a, b)?
A) (3, 3)  B) (2, 4)  C) a ValueError
(answer in the video)

Gotcha: Not a @ b: it's a @ b.T. np.inner(a, b.T) → ValueError: 3 vs 4; np.inner(a, b) → same as a @ b.T.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/inner?tab=animate

np.inner(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.inner, numpy inner, inner product, dot product, gram matrix, matrix multiplication, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a is (2, 3), b is (4, 3). What shape is np.inner(a, b)? A) (3, 3)  B) (2, 4)  C) a ValueError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/inner.jpg
- Video: frontend/public/reels/numpy/inner.mp4


---

# NumPy: inv

## Title (pick one; first = recommended)

1. np.linalg.inv in 60 seconds: invert a 2x2 by hand #Shorts  (recommended)
2. Matrix inverse visualized: swap, negate, divide by det #Shorts
3. When np.linalg.inv fails: singular matrices #Shorts

## Description

```
How np.linalg.inv works: for [[4, 7], [2, 6]] the determinant is 10, so swapping the diagonal, negating the rest and dividing by 10 gives [[0.6, -0.7], [-0.2, 0.4]], and multiplying back gives the identity. The input must be square, the shape is unchanged, and a matrix with determinant 0 raises LinAlgError.

Quiz: What is np.linalg.inv([[4, 7], [2, 6]])[0, 1]?
A) 0.143  B) -0.7  C) 0.7  D) -7.0
(answer in the video)

Gotcha: Determinant zero? No inverse. inv([[4, 7], [2, 6]]) → [[0.6, -0.7], [-0.2, 0.4]]; inv([[1, 2], [2, 4]]) → LinAlgError: Singular matrix.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/inv?tab=animate

np.linalg.inv(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.linalg.inv, numpy inverse, matrix inverse, determinant, linear algebra, singular matrix, LinAlgError, identity matrix, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.linalg.inv([[4, 7], [2, 6]])[0, 1]? A) 0.143  B) -0.7  C) 0.7  D) -7.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/inv.jpg
- Video: frontend/public/reels/numpy/inv.mp4


---

# NumPy: linspace

## Title (pick one; first = recommended)

1. np.linspace in 60 seconds: count the points, not the gaps #Shorts  (recommended)
2. numpy.linspace visualized: both ends included #Shorts
3. Why np.linspace(0, 1, 10) doesn't step by 0.1 #Shorts

## Description

```
How np.linspace works: you give start, stop and a count, and it places num evenly spaced points with both ends included. num points make num - 1 gaps, so np.linspace(0, 1, 5) steps by 0.25 and always returns a 1-D array of shape (num,).

Quiz: What does np.linspace(0, 1, 5) return?
A) [0, .2, .4, .6, .8]  B) [0, .25, .5, .75, 1]  C) [.2, .4, .6, .8, 1]
(answer in the video)

Gotcha: num points make num − 1 gaps. np.linspace(0, 1, 10) → step 1/9 ≈ 0.111; np.linspace(0, 1, 11) → step 0.1, 1.0 included.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/linspace?tab=animate

np.linspace(0.0, 1.0, 5)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.linspace, numpy linspace, numpy.linspace, linspace vs arange, evenly spaced, fence post, array creation, numpy, NumPy, array shapes, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.linspace(0, 1, 5) return? A) [0, .2, .4, .6, .8]  B) [0, .25, .5, .75, 1]  C) [.2, .4, .6, .8, 1] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/linspace.jpg
- Video: frontend/public/reels/numpy/linspace.mp4


---

# NumPy: log

## Title (pick one; first = recommended)

1. np.log(0) doesn't crash: it's -inf! np.log in 60 seconds #Shorts  (recommended)
2. numpy.log visualized: the natural log, element by element #Shorts
3. Why np.log gives -inf and nan instead of an error #Shorts

## Description

```
How np.log works: it takes the natural logarithm of every element, so log(1) = 0 and inputs below 1 go negative. The shape never changes, (2, 4) in and (2, 4) out. np.log(0) is -inf and the log of a negative is nan, with a RuntimeWarning instead of an error, so add a small epsilon inside the log.

Quiz: What does np.log(np.array([0., -1.])) return?
A) a ValueError  B) [-inf, nan] with warnings  C) [0., 0.]
(answer in the video)

Gotcha: No error, just -inf and nan. np.log(p) → -inf where p == 0; np.log(p + 1e-12) → finite everywhere.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/log?tab=animate

np.log(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.log, numpy log, natural logarithm, numpy.log, log of zero, nan, inf, elementwise, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.log(np.array([0., -1.])) return? A) a ValueError  B) [-inf, nan] with warnings  C) [0., 0.] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/log.jpg
- Video: frontend/public/reels/numpy/log.mp4


---

# NumPy: matmul

## Title (pick one; first = recommended)

1. np.matmul in 60 seconds: why (2,3) @ (3,2) = (2,2) #Shorts  (recommended)
2. NumPy matrix multiplication, visualized: row times column #Shorts
3. In NumPy, a * b is NOT matmul #Shorts

## Description

```
How np.matmul (the @ operator) works: every output cell is one row of a times one column of b, multiplied pairwise and added up. The inner sizes must match and are summed away, so (2, 3) @ (3, 2) gives (2, 2); a * b is elementwise.

Quiz: What shape does (2, 3) @ (3, 2) give?
A) (3, 3)  B) (2, 2)  C) (3, 2)  D) an error
(answer in the video)

Gotcha: a * b is not matmul. a * b → elementwise, not matmul; a @ b → matrix product.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/matmul?tab=animate

np.matmul(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.matmul, numpy matmul, matrix multiplication, @ operator, dot product, numpy, array shapes, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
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
- Thumbnail: frontend/public/reels/numpy/matmul.jpg
- Video: frontend/public/reels/numpy/matmul.mp4


---

# NumPy: max

## Title (pick one; first = recommended)

1. np.max in 60 seconds: why (2, 4) with axis=1 gives (2,) #Shorts  (recommended)
2. numpy max visualized: a knock-out along each row #Shorts
3. np.max returns values only, not indices! #Shorts

## Description

```
How np.max works: along the chosen axis every row (or column) holds a knock-out and only the winning value is kept. Reducing axis 1 of a (2, 4) array removes that axis, giving shape (2,), or (2, 1) with keepdims=True. Unlike torch.max with a dim, it returns values only; use np.argmax for positions.

Quiz: What shape is np.max(x, axis=1) for a (2, 4) x?
A) shape (2,)  B) shape (4,)  C) a (values, indices) pair
(answer in the video)

Gotcha: Values only, no indices. vals, idx = np.max(x, axis=1) → silently 7 and 8; np.argmax(x, axis=1) → positions [1 2].

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/max?tab=animate

np.max(x, axis=1, keepdims=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.max, numpy max, numpy.max, np.argmax, axis, keepdims, reduction, array shapes, torch.max vs np.max, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What shape is np.max(x, axis=1) for a (2, 4) x? A) shape (2,)  B) shape (4,)  C) a (values, indices) pair Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/max.jpg
- Video: frontend/public/reels/numpy/max.mp4


---

# NumPy: maximum

## Title (pick one; first = recommended)

1. np.maximum in 60 seconds: ReLU in one call #Shorts  (recommended)
2. np.maximum vs np.max: compare vs reduce #Shorts
3. np.max(x, y) is a TypeError! Use np.maximum #Shorts

## Description

```
How np.maximum works: it compares two arrays element by element and keeps the larger value, broadcasting like +. A (3, 4) array against a (4,) row of zeros gives a (3, 4) result: negatives become 0, which is ReLU. Don't confuse it with np.max, which reduces and takes axis as its second argument.

Quiz: x has shape (3, 4). Which call returns shape (3, 4)?
A) np.max(x)  B) np.max(x, axis=1)  C) np.maximum(x, 0)
(answer in the video)

Gotcha: np.max is not np.maximum. np.max(x, y) → TypeError: y is the axis; np.maximum(x, y) → elementwise, shape (3, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/maximum?tab=animate

np.maximum(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.maximum, numpy maximum, np.max, elementwise maximum, ReLU, broadcasting, numpy ufunc, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (3, 4). Which call returns shape (3, 4)? A) np.max(x)  B) np.max(x, axis=1)  C) np.maximum(x, 0) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/maximum.jpg
- Video: frontend/public/reels/numpy/maximum.mp4


---

# NumPy: mean

## Title (pick one; first = recommended)

1. np.mean in 60 seconds: what does axis=1 average? #Shorts  (recommended)
2. numpy.mean visualized: add each row, divide by n #Shorts
3. Why x - x.mean(axis=1) fails: use keepdims=True #Shorts

## Description

```
How np.mean works along an axis: with axis=1 each row of a (2, 3) array is added up and divided by 3, so [[0, 1, 2], [3, 4, 5]] gives [1., 4.]. The averaged axis disappears unless you pass keepdims=True, which you need to center rows with x - x.mean(axis=1, keepdims=True).

Quiz: x is (2, 3). Shape of np.mean(x, axis=1)?
A) (3,)  B) (2,)  C) (2, 3)  D) ()
(answer in the video)

Gotcha: Centering rows? Use keepdims. x - x.mean(axis=1) → (3, 4) - (3,): broadcast error; x - x.mean(axis=1, keepdims=True) → (3, 4) - (3, 1): works.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/mean?tab=animate

np.mean(x, axis=1, keepdims=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.mean, numpy mean, numpy.mean, average, axis, keepdims, reduction, broadcasting, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3). Shape of np.mean(x, axis=1)? A) (3,)  B) (2,)  C) (2, 3)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/mean.jpg
- Video: frontend/public/reels/numpy/mean.mp4


---

# NumPy: median

## Title (pick one; first = recommended)

1. np.median in 60 seconds: sort, then take the middle #Shorts  (recommended)
2. np.median([1, 2, 3, 4]) is 2.5, not 2! #Shorts
3. np.median vs torch.median: even counts explained #Shorts

## Description

```
How np.median works: each slice along the axis is sorted and the middle value is picked, so the axis disappears and a (2, 5) array with axis=1 gives (2,). With an even count NumPy averages the two middle values, while torch.median returns the lower one.

Quiz: What is np.median([1, 2, 3, 4])?
A) 2  B) 2.5  C) 3
(answer in the video)

Gotcha: Even count? NumPy averages. np.median([1, 2, 3, 4]) → 2.5: mean of the middle two; torch.median(t) → 2: the lower middle.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/median?tab=animate

np.median(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.median, numpy median, median, torch.median, reduction, axis, statistics, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.median([1, 2, 3, 4])? A) 2  B) 2.5  C) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/median.jpg
- Video: frontend/public/reels/numpy/median.mp4


---

# NumPy: meshgrid

## Title (pick one; first = recommended)

1. np.meshgrid in 60 seconds: why the shape is (len(y), len(x)) #Shorts  (recommended)
2. numpy.meshgrid visualized: X runs across, Y runs down #Shorts
3. np.meshgrid 'xy' vs 'ij' indexing explained #Shorts

## Description

```
How np.meshgrid works: X copies x into every row and Y copies y down every column, so each cell pairs into one (x, y) grid point. With the default indexing='xy' both grids have shape (len(y), len(x)); indexing='ij' gives (len(x), len(y)).

Quiz: len(x) is 4, len(y) is 3. What is np.meshgrid(x, y)[0].shape?
A) (4, 3)  B) (3, 4)  C) (12,)  D) (4, 4)
(answer in the video)

Gotcha: Default indexing is 'xy'. np.meshgrid(x, y) → (2, 3): rows follow y; np.meshgrid(x, y, indexing='ij') → (3, 2): rows follow x.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/meshgrid?tab=animate

np.meshgrid(x, y, indexing='xy')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.meshgrid, numpy meshgrid, numpy.meshgrid, coordinate grid, indexing xy ij, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: len(x) is 4, len(y) is 3. What is np.meshgrid(x, y)[0].shape? A) (4, 3)  B) (3, 4)  C) (12,)  D) (4, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/meshgrid.jpg
- Video: frontend/public/reels/numpy/meshgrid.mp4


---

# NumPy: min

## Title (pick one; first = recommended)

1. np.min in 60 seconds: values only, and which axis disappears #Shorts  (recommended)
2. numpy min visualized: a knock-out for the smallest value #Shorts
3. np.min vs np.minimum: don't mix them up #Shorts

## Description

```
How np.min works: along axis=1 each row of a (2, 4) array shrinks to its smallest value, so [[5, 2, 9, 4], [7, 3, 6, 1]] gives [2, 1] with shape (2,). It returns values only (np.argmin gives positions), with no axis it returns a single scalar of shape (), and np.minimum is the elementwise comparison of two arrays.

Quiz: x has shape (3, 4). What is np.min(x).shape?
A) (3,)  B) (4,)  C) ()  D) (1, 1)
(answer in the video)

Gotcha: np.min(x, y) is not minimum. np.min(x, y) → y is taken as the axis; np.minimum(x, y) → elementwise smaller.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/min?tab=animate

np.min(x, axis=1, keepdims=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.min, numpy min, numpy.min, np.minimum, np.argmin, axis, keepdims, reduction, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (3, 4). What is np.min(x).shape? A) (3,)  B) (4,)  C) ()  D) (1, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/min.jpg
- Video: frontend/public/reels/numpy/min.mp4


---

# NumPy: minimum

## Title (pick one; first = recommended)

1. np.minimum in 60 seconds: a per-column ceiling #Shorts  (recommended)
2. np.minimum vs np.min: compare vs reduce #Shorts
3. numpy.minimum and broadcasting, visualized #Shorts

## Description

```
How np.minimum works: it compares two arrays element by element, after broadcasting, and keeps the smaller value. A (3, 4) array against a (4,) row of caps gives a (3, 4) result, while np.min reduces an axis and treats its second argument as an axis.

Quiz: x is (3, 4). What is np.minimum(x, 0).shape?
A) (3, 4)  B) (4,)  C) a scalar, ()
(answer in the video)

Gotcha: np.min reduces, np.minimum compares. np.min(x, 5) → AxisError: 5 is an axis; np.minimum(x, 5) → caps every value at 5.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/minimum?tab=animate

np.minimum(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.minimum, numpy minimum, np.min, elementwise, broadcasting, clip, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). What is np.minimum(x, 0).shape? A) (3, 4)  B) (4,)  C) a scalar, () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/minimum.jpg
- Video: frontend/public/reels/numpy/minimum.mp4


---

# NumPy: mod

## Title (pick one; first = recommended)

1. np.mod in 60 seconds: why -7 % 3 is 2 #Shorts  (recommended)
2. numpy.mod visualized: remainders with broadcasting #Shorts
3. np.mod vs np.fmod: the sign trap #Shorts

## Description

```
How np.mod works: every element of x is divided by y and the remainder is kept, with y broadcast from the right, so a (3, 4) array mod a (4,) row of divisors gives (3, 4). The result takes the sign of the divisor, so np.mod(-7, 3) is 2, while np.fmod(-7, 3) gives the C-style -1.

Quiz: What is np.mod(-7, 3)?
A) -1  B) 1  C) 2  D) -2
(answer in the video)

Gotcha: Sign follows the divisor. np.mod(-7, 3) → 2, sign of the divisor; np.fmod(-7, 3) → -1, sign of the dividend.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/mod?tab=animate

np.mod(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.mod, numpy mod, numpy remainder, modulo, np.fmod, negative modulo, broadcasting, array shapes, python, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.mod(-7, 3)? A) -1  B) 1  C) 2  D) -2 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/mod.jpg
- Video: frontend/public/reels/numpy/mod.mp4


---

# NumPy: multiply

## Title (pick one; first = recommended)

1. np.multiply in 60 seconds: a times table from (3,1) * (1,4) #Shorts  (recommended)
2. NumPy * is not matmul: (2,3) * (3,2) is an error #Shorts
3. numpy.multiply and broadcasting, visualized #Shorts

## Description

```
How np.multiply works: it multiplies matching cells, with no sum, after broadcasting the shapes from the right. A (3, 1) column times a (1, 4) row stretches into a (3, 4) times table, while (2, 3) * (3, 2) fails to broadcast; use @ for the matrix product.

Quiz: x is (2, 3), y is (3, 2). What does x * y do?
A) Matrix product, (2, 2)  B) Gives shape (3, 3)  C) Raises a broadcasting error
(answer in the video)

Gotcha: * is not matmul. x * y  # (2, 3) * (3, 2) → ValueError: can't broadcast; x @ y → matrix product, (2, 2).

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/multiply?tab=animate

np.multiply(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.multiply, numpy multiply, elementwise multiplication, broadcasting, outer product, matmul, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3), y is (3, 2). What does x * y do? A) Matrix product, (2, 2)  B) Gives shape (3, 3)  C) Raises a broadcasting error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/multiply.jpg
- Video: frontend/public/reels/numpy/multiply.mp4


---

# NumPy: nonzero

## Title (pick one; first = recommended)

1. np.nonzero in 60 seconds: where are the non-zero values? #Shorts  (recommended)
2. numpy.nonzero visualized: one index array per axis #Shorts
3. np.nonzero always returns a tuple, even in 1-D #Shorts

## Description

```
How np.nonzero works: it returns where the non-zero values are, as a tuple with one index array per axis. For [[0, 3, 0], [5, 0, 7]] you get rows [0, 1, 1] and columns [1, 0, 2], each of shape (3,), read in pairs.

Quiz: What is np.nonzero(x) for x = [[0, 3, 0], [5, 0, 7]]?
A) [3, 5, 7]  B) ([0, 1, 1], [1, 0, 2])  C) [[0, 1], [1, 0], [1, 2]]
(answer in the video)

Gotcha: Always a tuple, even in 1-D. np.nonzero(a) → (array([1, 3, 4]),); np.nonzero(a)[0] → array([1, 3, 4]).

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/nonzero?tab=animate

np.nonzero(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.nonzero, numpy nonzero, numpy.nonzero, indices, boolean mask, argwhere, fancy indexing, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.nonzero(x) for x = [[0, 3, 0], [5, 0, 7]]? A) [3, 5, 7]  B) ([0, 1, 1], [1, 0, 2])  C) [[0, 1], [1, 0], [1, 2]] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/nonzero.jpg
- Video: frontend/public/reels/numpy/nonzero.mp4


---

# NumPy: norm

## Title (pick one; first = recommended)

1. np.linalg.norm in 60 seconds: the length of every row #Shorts  (recommended)
2. numpy norm visualized: square, sum, square root #Shorts
3. There is no np.norm! np.linalg.norm explained #Shorts

## Description

```
How np.linalg.norm works: square every entry, add them up and take the square root. With axis=1 each row of a (2, 4) array is one vector, giving lengths [3, 4] and shape (2,); with no axis you get the Frobenius norm, 5.0.

Quiz: x is (2, 4). What shape is np.linalg.norm(x, axis=1)?
A) (4,)  B) (2,)  C) (2, 1)  D) ()
(answer in the video)

Gotcha: It lives in np.linalg. np.norm(x) → AttributeError; np.linalg.norm(x) → Frobenius norm: 5.0.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/norm?tab=animate

np.linalg.norm(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.linalg.norm, numpy norm, L2 norm, Euclidean norm, Frobenius norm, vector length, axis, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 4). What shape is np.linalg.norm(x, axis=1)? A) (4,)  B) (2,)  C) (2, 1)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/norm.jpg
- Video: frontend/public/reels/numpy/norm.mp4


---

# NumPy: ones

## Title (pick one; first = recommended)

1. np.ones in 60 seconds: shape in, ones out #Shorts  (recommended)
2. Why np.ones(2, 3) raises a TypeError #Shorts
3. What does print(np.ones(3)) show? NumPy quiz #Shorts

## Description

```
How np.ones works: you pass a shape and get a new array of exactly that shape with every cell set to 1. The default dtype is float64, so values print as 1. — and the shape must be one tuple, because np.ones(2, 3) reads 3 as the dtype.

Quiz: What does print(np.ones(3)) show?
A) [1 1 1]  B) [1. 1. 1.]  C) [[1.] [1.] [1.]]
(answer in the video)

Gotcha: One tuple, not two numbers. np.ones(2, 3) → TypeError: 3 is read as dtype; np.ones((2, 3)) → shape (2, 3).

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/ones?tab=animate

np.ones((2, 3))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.ones, numpy ones, numpy.ones, array creation, float64, dtype, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does print(np.ones(3)) show? A) [1 1 1]  B) [1. 1. 1.]  C) [[1.] [1.] [1.]] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/ones.jpg
- Video: frontend/public/reels/numpy/ones.mp4


---

# NumPy: ones_like

## Title (pick one; first = recommended)

1. np.ones_like in 60 seconds: same shape, same dtype #Shorts  (recommended)
2. np.ones_like vs x / x: the NaN trap #Shorts
3. numpy.ones_like visualized: values ignored, shape copied #Shorts

## Description

```
How np.ones_like works: it reads only x's shape and dtype, ignores its values, and returns a fresh array of ones. A (2, 3) array gives (2, 3) ones, an int64 input gives int64 ones, and unlike x / x it never produces NaN where x is 0.

Quiz: x = np.arange(4) (int64). What does print(np.ones_like(x)) show?
A) [1. 1. 1. 1.]  B) [1 1 1 1]  C) [0 1 2 3]
(answer in the video)

Gotcha: x / x is not ones. x / x → nan where x is 0; np.ones_like(x) → always exactly 1.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/ones_like?tab=animate

np.ones_like(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.ones_like, numpy ones_like, np.ones, dtype, int64, nan, array creation, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(4) (int64). What does print(np.ones_like(x)) show? A) [1. 1. 1. 1.]  B) [1 1 1 1]  C) [0 1 2 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/ones_like.jpg
- Video: frontend/public/reels/numpy/ones_like.mp4


---

# NumPy: outer

## Title (pick one; first = recommended)

1. np.outer in 60 seconds: (3,) and (4,) make (3, 4) #Shorts  (recommended)
2. Outer product visualized: a multiplication table #Shorts
3. np.outer flattens 2-D inputs! #Shorts

## Description

```
How np.outer works: every element of a multiplies every element of b, filling a table with one row per element of a and one column per element of b, so (3,) and (4,) give (3, 4). Nothing is summed, and N-D inputs are flattened first; use np.multiply.outer for a true N-D outer product.

Quiz: a.shape == (3,), b.shape == (4,). What is np.outer(a, b).shape?
A) (), one number  B) (3, 4)  C) (4, 3)  D) an error
(answer in the video)

Gotcha: N-D inputs get flattened. np.outer(a2, b) → a2 is (2, 3): gives (6, 4); np.multiply.outer(a2, b) → gives (2, 3, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/outer?tab=animate

np.outer(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.outer, numpy outer, outer product, multiplication table, np.multiply.outer, linear algebra, vectors, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a.shape == (3,), b.shape == (4,). What is np.outer(a, b).shape? A) (), one number  B) (3, 4)  C) (4, 3)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/outer.jpg
- Video: frontend/public/reels/numpy/outer.mp4


---

# NumPy: pad

## Title (pick one; first = recommended)

1. np.pad in 60 seconds: why (8, 28, 28) becomes (12, 32, 32) #Shorts  (recommended)
2. numpy.pad visualized: a ring of zeros, (2, 2) to (4, 4) #Shorts
3. np.pad pads the batch axis too! #Shorts

## Description

```
How np.pad works: it frames an array, and constant mode fills the frame with zeros, so a (2, 2) array padded by 1 becomes (4, 4). A single int pads every axis, including a batch axis; pass ((0, 0), (p, p), (p, p)) to pad only height and width.

Quiz: imgs is (8, 28, 28). What shape is np.pad(imgs, 2)?
A) (8, 32, 32)  B) (12, 32, 32)  C) (8, 30, 30)
(answer in the video)

Gotcha: An int pads every axis. np.pad(imgs, 2) → (12, 32, 32): batch padded too; np.pad(imgs, ((0, 0), (2, 2), (2, 2))) → (8, 32, 32).

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/pad?tab=animate

np.pad(x, 1, mode='constant')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.pad, numpy pad, numpy.pad, padding, zero padding, convolution, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: imgs is (8, 28, 28). What shape is np.pad(imgs, 2)? A) (8, 32, 32)  B) (12, 32, 32)  C) (8, 30, 30) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/pad.jpg
- Video: frontend/public/reels/numpy/pad.mp4


---

# NumPy: power

## Title (pick one; first = recommended)

1. np.power in 60 seconds: and why -2 ** 2 is -4 #Shorts  (recommended)
2. numpy.power visualized: every element through x squared #Shorts
3. -2 ** 2 = -4?! The Python power precedence trap #Shorts

## Description

```
How np.power works: every element is raised to the exponent on its own, so squaring [[0, 1, 2, 3], [4, 5, 6, 7]] gives [[0, 1, 4, 9], [16, 25, 36, 49]] and a (2, 4) array stays (2, 4). Watch out: ** binds tighter than unary minus, so -2 ** 2 is -4.

Quiz: What does -2 ** 2 give?
A) 4  B) -4  C) 0.25  D) an error
(answer in the video)

Gotcha: -2 ** 2 is -4, not 4. -2 ** 2 → -4, it means -(2 ** 2); (-2) ** 2 → 4.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/power?tab=animate

np.power(x, 2.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.power, numpy power, numpy.power, exponent, operator precedence, elementwise, python, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does -2 ** 2 give? A) 4  B) -4  C) 0.25  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/power.jpg
- Video: frontend/public/reels/numpy/power.mp4


---

# NumPy: prod

## Title (pick one; first = recommended)

1. np.prod in 60 seconds: multiply along an axis #Shorts  (recommended)
2. numpy.prod visualized: why (2, 4) with axis=1 gives (2,) #Shorts
3. np.prod overflows silently! 25! comes out wrong #Shorts

## Description

```
How np.prod works: with axis=1 each row of a (2, 4) array multiplies into one number, so [[1, 2, 3, 4], [2, 2, 2, 2]] gives [24, 16] with shape (2,). The multiplied axis disappears unless you pass keepdims=True, and integer products overflow silently, so use a float dtype for big products.

Quiz: x is (2, 4). What shape is np.prod(x, axis=1)?
A) (4,)  B) (2,)  C) (2, 1)  D) ()
(answer in the video)

Gotcha: Integer products overflow silently. np.prod(np.arange(1, 26)) → 7034535277573963776, wrapped; np.prod(np.arange(1, 26), dtype=float) → 1.55e+25, correct.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/prod?tab=animate

np.prod(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.prod, numpy prod, numpy.prod, product, reduction, keepdims, integer overflow, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 4). What shape is np.prod(x, axis=1)? A) (4,)  B) (2,)  C) (2, 1)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/prod.jpg
- Video: frontend/public/reels/numpy/prod.mp4


---

# NumPy: ravel

## Title (pick one; first = recommended)

1. np.ravel in 60 seconds: any shape into one flat line #Shorts  (recommended)
2. np.ravel vs flatten: view or copy? #Shorts
3. What shape does np.ravel give for (2, 3, 2)? #Shorts

## Description

```
How np.ravel works: it reads the array row by row, block by block, and lays every element out in one 1-D line, so (2, 3, 2) becomes (12,). It returns a view when it can, so edits can reach the original; x.flatten() always copies.

Quiz: x has shape (2, 3, 2). What is np.ravel(x).shape?
A) (2, 6)  B) (12,)  C) (1, 12)  D) (6, 2)
(answer in the video)

Gotcha: Ravel can be a view. np.ravel(x)[0] = 99 → a view: x changes too; x.flatten()[0] = 99 → a copy: x is safe.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/ravel?tab=animate

np.ravel(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.ravel, numpy ravel, flatten, view vs copy, row-major order, reshape, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (2, 3, 2). What is np.ravel(x).shape? A) (2, 6)  B) (12,)  C) (1, 12)  D) (6, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/ravel.jpg
- Video: frontend/public/reels/numpy/ravel.mp4


---

# NumPy: repeat

## Title (pick one; first = recommended)

1. np.repeat in 60 seconds: [a, b] becomes [a, a, b, b] #Shorts  (recommended)
2. np.repeat vs np.tile: element or whole block? #Shorts
3. numpy.repeat along an axis, visualized #Shorts

## Description

```
How np.repeat works: each element is copied in place, right next to itself, along the chosen axis. np.repeat(x, 2, axis=1) turns a (2, 3) array into (2, 6). np.tile repeats the whole block instead.

Quiz: What is np.repeat([1, 2, 3], 2)?
A) [1, 2, 3, 1, 2, 3]  B) [1, 1, 2, 2, 3, 3]  C) [[1, 2, 3], [1, 2, 3]]
(answer in the video)

Gotcha: np.tile repeats the whole block. np.repeat([1, 2], 2) → [1, 1, 2, 2]: each element; np.tile([1, 2], 2) → [1, 2, 1, 2]: the whole block.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/repeat?tab=animate

np.repeat(x, 2, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.repeat, numpy repeat, np.tile, repeat_interleave, array shapes, axis, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.repeat([1, 2, 3], 2)? A) [1, 2, 3, 1, 2, 3]  B) [1, 1, 2, 2, 3, 3]  C) [[1, 2, 3], [1, 2, 3]] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/repeat.jpg
- Video: frontend/public/reels/numpy/repeat.mp4


---

# NumPy: reshape

## Title (pick one; first = recommended)

1. np.reshape in 60 seconds: which reshape fails? #Shorts  (recommended)
2. numpy reshape visualized: read in order, cut into new rows #Shorts
3. np.reshape returns a view! Writes reach the original #Shorts

## Description

```
How np.reshape works: it reads the array in row-major order and cuts that strip into the new shape, so a (3, 4) array of 0..11 becomes (2, 6) with rows 0-5 and 6-11. The element count must match, so (5, 2) raises a ValueError, and the result is usually a view that shares memory with the original.

Quiz: x is (3, 4). Which np.reshape(x, shape) fails?
A) (2, 6)  B) (4, -1)  C) (5, 2)  D) (2, 2, 3)
(answer in the video)

Gotcha: It's a view: writes reach x. y = x.reshape(2, 6) → a view: shares x's memory; y[0, 0] = 99 → x[0, 0] is now 99 too; y = x.reshape(2, 6).copy() → independent data.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/reshape?tab=animate

np.reshape(x, (2, 6))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.reshape, numpy reshape, numpy, row-major order, view vs copy, array shapes, -1 in reshape, ValueError, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). Which np.reshape(x, shape) fails? A) (2, 6)  B) (4, -1)  C) (5, 2)  D) (2, 2, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/reshape.jpg
- Video: frontend/public/reels/numpy/reshape.mp4


---

# NumPy: roll

## Title (pick one; first = recommended)

1. np.roll in 60 seconds: a circular shift, visualized #Shorts  (recommended)
2. What is np.roll([1, 2, 3, 4], 1)? #Shorts
3. np.roll without axis flattens first! numpy.roll explained #Shorts

## Description

```
How np.roll works: every element shifts along an axis and whatever falls off the end wraps around to the front, so the shape never changes. Without axis, NumPy flattens the array first, so values leak from one row into the next.

Quiz: What is np.roll(np.array([1, 2, 3, 4]), 1)?
A) [2, 3, 4, 1]  B) [4, 1, 2, 3]  C) [0, 1, 2, 3]
(answer in the video)

Gotcha: No axis? It flattens first. np.roll(x, 1, axis=1) → row 0: [3, 0, 1, 2]; np.roll(x, 1) → row 0: [11, 0, 1, 2].

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/roll?tab=animate

np.roll(x, 1, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.roll, numpy roll, numpy.roll, circular shift, wrap around, numpy, array shapes, axis, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.roll(np.array([1, 2, 3, 4]), 1)? A) [2, 3, 4, 1]  B) [4, 1, 2, 3]  C) [0, 1, 2, 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/roll.jpg
- Video: frontend/public/reels/numpy/roll.mp4


---

# NumPy: round

## Title (pick one; first = recommended)

1. np.round in 60 seconds: why 2.5 rounds to 2 #Shorts  (recommended)
2. NumPy banker's rounding: 0.5 → 0, 1.5 → 2, 2.5 → 2 #Shorts
3. np.round visualized: halves go to even #Shorts

## Description

```
How np.round works: every element snaps to the nearest value, and exact halves go to the even neighbour (round half to even), so 0.5, 1.5 and 2.5 become 0, 2 and 2. It is elementwise and keeps the float dtype; for half-up rounding of non-negative values use np.floor(x + 0.5).

Quiz: What is np.round(np.array([0.5, 1.5, 2.5]))?
A) [1., 2., 3.]  B) [0., 2., 2.]  C) [0., 1., 2.]
(answer in the video)

Gotcha: Need half up? Add 0.5, floor. np.round(2.5) → 2.0: half to even; np.floor(2.5 + 0.5) → 3.0: half up, for x ≥ 0.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/round?tab=animate

np.round(x, 0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.round, numpy round, np.around, banker's rounding, round half to even, rounding, floating point, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.round(np.array([0.5, 1.5, 2.5]))? A) [1., 2., 3.]  B) [0., 2., 2.]  C) [0., 1., 2.] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/round.jpg
- Video: frontend/public/reels/numpy/round.mp4


---

# NumPy: searchsorted

## Title (pick one; first = recommended)

1. np.searchsorted in 60 seconds: where would each value go? #Shorts  (recommended)
2. numpy searchsorted visualized: slots in a sorted array #Shorts
3. np.searchsorted silently fails on unsorted arrays! #Shorts

## Description

```
How np.searchsorted works: for each value in v it finds the slot in the sorted array a where it would be inserted to keep a sorted. With a = [1, 3, 5, 7] and v = [4, 0, 8, 3] the slots are [2, 0, 4, 1]; the output has v's shape. a must already be sorted, and NumPy never checks.

Quiz: a = [1, 3, 5, 7]. What is np.searchsorted(a, 8)?
A) 3  B) 4  C) -1  D) an IndexError
(answer in the video)

Gotcha: a must be sorted. np.searchsorted([5, 1, 3], 2) → 2: meaningless, no error; np.searchsorted([1, 3, 5], 2) → 1: a is sorted.

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/searchsorted?tab=animate

np.searchsorted(a, v)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.searchsorted, numpy searchsorted, binary search, insertion index, sorted array, bucketing, numpy tutorial, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a = [1, 3, 5, 7]. What is np.searchsorted(a, 8)? A) 3  B) 4  C) -1  D) an IndexError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/searchsorted.jpg
- Video: frontend/public/reels/numpy/searchsorted.mp4


---

# NumPy: sign

## Title (pick one; first = recommended)

1. np.sign in 60 seconds: -1, 0 or +1 for every element #Shorts  (recommended)
2. What is np.sign(0)? And np.sign(nan)? #Shorts
3. numpy.sign visualized: keep the direction, drop the size #Shorts

## Description

```
How np.sign works: every negative becomes -1, every positive +1, and zero stays exactly 0. It is elementwise, so a (2, 4) array gives a (2, 4) result and floats stay floats. NaN has no sign, so it stays NaN.

Quiz: What is np.sign(np.array([-2.5, 0., np.nan]))?
A) [-1., 0., 0.]  B) [-1., 1., nan]  C) [-1., 0., nan]
(answer in the video)

Gotcha: Zero gives 0, NaN stays NaN. np.sign(0.0) → 0.0, not 1.0; np.sign(np.nan) → nan, it survives.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/sign?tab=animate

np.sign(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.sign, numpy sign, numpy.sign, sign function, elementwise, nan, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.sign(np.array([-2.5, 0., np.nan]))? A) [-1., 0., 0.]  B) [-1., 1., nan]  C) [-1., 0., nan] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/sign.jpg
- Video: frontend/public/reels/numpy/sign.mp4


---

# NumPy: sin

## Title (pick one; first = recommended)

1. np.sin in 60 seconds: why np.sin(90) is not 1 #Shorts  (recommended)
2. numpy.sin visualized: every angle through the sine curve #Shorts
3. Radians vs degrees: the np.sin trap #Shorts

## Description

```
How np.sin works: every element is read as an angle in radians and goes through the sine curve on its own, so a (2, 4) array stays (2, 4) and every output lies between -1 and 1. Angles in degrees must be converted with np.deg2rad first: np.sin(90) is about 0.894, not 1.

Quiz: What does np.sin(90) return?
A) 1.0  B) about 0.894  C) 0.0  D) -1.0
(answer in the video)

Gotcha: Radians, not degrees. np.sin(90) → 0.894, read as radians; np.sin(np.deg2rad(90)) → 1.0.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/sin?tab=animate

np.sin(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.sin, numpy sin, numpy.sin, sine, radians, degrees, deg2rad, elementwise, trigonometry, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.sin(90) return? A) 1.0  B) about 0.894  C) 0.0  D) -1.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/sin.jpg
- Video: frontend/public/reels/numpy/sin.mp4


---

# NumPy: sort

## Title (pick one; first = recommended)

1. np.sort in 60 seconds: every row sorted on its own #Shorts  (recommended)
2. numpy sort visualized: bars glide into order #Shorts
3. x.sort() returns None! np.sort vs x.sort in numpy #Shorts

## Description

```
How np.sort works: with the default axis=-1 each row is sorted on its own in ascending order, and values never move between rows. The shape is unchanged, (2, 3) in, (2, 3) out. Beware: the method x.sort() sorts in place and returns None, while np.sort returns a sorted copy.

Quiz: What is np.sort(x)[1] for x = [[4, 1, 3], [2, 8, 5]]?
A) [8, 5, 2]  B) [4, 8, 5]  C) [2, 5, 8]  D) [1, 2, 3]
(answer in the video)

Gotcha: x.sort() returns None. y = x.sort() → in place, y is None; y = np.sort(x) → a sorted copy.

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/sort?tab=animate

np.sort(x, axis=-1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.sort, numpy sort, sorting, axis, in-place sort, argsort, array shapes, numpy tutorial, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.sort(x)[1] for x = [[4, 1, 3], [2, 8, 5]]? A) [8, 5, 2]  B) [4, 8, 5]  C) [2, 5, 8]  D) [1, 2, 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/sort.jpg
- Video: frontend/public/reels/numpy/sort.mp4


---

# NumPy: split

## Title (pick one; first = recommended)

1. np.split in 60 seconds: (4,4) into two (4,2) pieces #Shorts  (recommended)
2. numpy split visualized: equal pieces along an axis #Shorts
3. np.split vs np.array_split: why 6 into 4 fails #Shorts

## Description

```
How np.split works: it cuts an array into equal pieces along an axis and returns them as a list of views. np.split(x, 2, axis=1) turns a (4, 4) array into two (4, 2) pieces. The division must be even; use np.array_split for uneven pieces.

Quiz: x is (4, 4). What is np.split(x, 2, axis=1)?
A) two (2, 4) arrays  B) two (4, 2) arrays  C) one (4, 2) array
(answer in the video)

Gotcha: The cut must be even. np.split(np.arange(6), 4) → ValueError: not equal; np.array_split(np.arange(6), 4) → sizes 2, 2, 1, 1.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/split?tab=animate

np.split(x, 2, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.split, numpy split, np.array_split, numpy, array shapes, axis, views, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (4, 4). What is np.split(x, 2, axis=1)? A) two (2, 4) arrays  B) two (4, 2) arrays  C) one (4, 2) array Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/split.jpg
- Video: frontend/public/reels/numpy/split.mp4


---

# NumPy: sqrt

## Title (pick one; first = recommended)

1. np.sqrt in 60 seconds: why sqrt(-4) is nan #Shorts  (recommended)
2. numpy sqrt visualized: elementwise roots, same shape #Shorts
3. np.sqrt vs np.emath.sqrt: negative numbers explained #Shorts

## Description

```
How np.sqrt works: every element goes through the square-root curve on its own, so a (2, 4) array of perfect squares 0 to 49 becomes 0 to 7, still (2, 4) but as float64. A negative input gives nan with a RuntimeWarning instead of an error; np.emath.sqrt(-4) returns the complex root 2j.

Quiz: What does np.sqrt(np.array([-4.])) return?
A) array([-2.])  B) array([2j])  C) array([nan])  D) a ValueError
(answer in the video)

Gotcha: Negative input: nan, not an error. np.sqrt(np.array([-4.])) → array([nan]) + RuntimeWarning; np.emath.sqrt(-4) → 2j, a complex root.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/sqrt?tab=animate

np.sqrt(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.sqrt, numpy sqrt, square root, elementwise, nan, np.emath.sqrt, float64, array shapes, numpy tutorial, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.sqrt(np.array([-4.])) return? A) array([-2.])  B) array([2j])  C) array([nan])  D) a ValueError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/sqrt.jpg
- Video: frontend/public/reels/numpy/sqrt.mp4


---

# NumPy: square

## Title (pick one; first = recommended)

1. np.square in 60 seconds: why -3 and 3 both give 9 #Shorts  (recommended)
2. np.square visualized on the parabola #Shorts
3. np.square int32 overflow: the silent bug #Shorts

## Description

```
How np.square works: it multiplies every element by itself, so the output is never negative and -3 and 3 both become 9. It is elementwise, so the shape and dtype are kept, which means int32 squares can overflow silently.

Quiz: What is np.square(np.array([-3, 3]))?
A) [-9, 9]  B) [9, 9]  C) [-6, 6]
(answer in the video)

Gotcha: int32 squares overflow silently. np.square(np.int32([100000])) → [1410065408]: overflow; np.square(x.astype(np.int64)) → [10000000000].

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/square?tab=animate

np.square(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.square, numpy square, numpy, elementwise, parabola, integer overflow, dtype, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.square(np.array([-3, 3]))? A) [-9, 9]  B) [9, 9]  C) [-6, 6] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/square.jpg
- Video: frontend/public/reels/numpy/square.mp4


---

# NumPy: squeeze

## Title (pick one; first = recommended)

1. np.squeeze in 60 seconds: (1, 4) to (4,) #Shorts  (recommended)
2. np.squeeze raises ValueError where torch stays silent #Shorts
3. numpy.squeeze visualized: drop size-1 axes #Shorts

## Description

```
How np.squeeze works: it removes a size-1 axis without moving any values, so a (1, 4) row becomes a (4,) vector, and with no axis every size-1 axis goes. Unlike torch, NumPy raises ValueError if the named axis does not have size 1.

Quiz: What does np.squeeze(np.zeros((3, 4)), axis=0) do?
A) returns (3, 4) unchanged  B) raises ValueError  C) returns shape (4,)
(answer in the video)

Gotcha: Size isn't 1? ValueError. np.squeeze(x, axis=0) → x is (1, 4): gives (4,); np.squeeze(z, axis=0) → z is (3, 4): ValueError.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/squeeze?tab=animate

np.squeeze(x, axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.squeeze, numpy squeeze, numpy.squeeze, size-1 axis, remove dimension, ValueError, array shapes, view, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.squeeze(np.zeros((3, 4)), axis=0) do? A) returns (3, 4) unchanged  B) raises ValueError  C) returns shape (4,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/squeeze.jpg
- Video: frontend/public/reels/numpy/squeeze.mp4


---

# NumPy: stack

## Title (pick one; first = recommended)

1. np.stack in 60 seconds: why two (2,3) arrays give (2,2,3) #Shorts  (recommended)
2. np.stack vs np.concatenate: new axis or old one? #Shorts
3. numpy.stack visualized: arrays piled along a new axis #Shorts

## Description

```
How np.stack works: it piles same-shaped arrays along a brand new axis, so out[0] is a and out[1] is b. Two (2, 3) arrays become (2, 2, 3), while np.concatenate would glue them into (4, 3).

Quiz: a and b are both (2, 3). What is np.stack([a, b]).shape?
A) (4, 3)  B) (2, 6)  C) (2, 2, 3)  D) (2, 3, 2)
(answer in the video)

Gotcha: stack adds an axis, concatenate doesn't. np.concatenate([a, b]) → shape (4, 3): no new axis; np.stack([a, b]) → shape (2, 2, 3): a new axis.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/stack?tab=animate

np.stack([a, b], axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.stack, numpy stack, numpy.stack, np.concatenate, new axis, array shapes, numpy, batching, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a and b are both (2, 3). What is np.stack([a, b]).shape? A) (4, 3)  B) (2, 6)  C) (2, 2, 3)  D) (2, 3, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/stack.jpg
- Video: frontend/public/reels/numpy/stack.mp4


---

# NumPy: std

## Title (pick one; first = recommended)

1. np.std in 60 seconds: double the data, double the spread #Shorts  (recommended)
2. numpy.std visualized: square root of the average squared distance #Shorts
3. np.std vs torch.std: why the numbers differ (ddof) #Shorts

## Description

```
How np.std works: for each row it finds the mean, averages the squared distances from it, and takes the square root, so [1, 3, 1, 3] gives 1 and [2, 6, 2, 6] gives 2. The reduced axis disappears: (2, 4) with axis=1 gives (2,). np.std divides by n by default; pass ddof=1 to match torch.std.

Quiz: Row 1 is row 0 times 2. Its np.std is…
A) the same  B) 2 times bigger  C) 4 times bigger
(answer in the video)

Gotcha: Match torch.std? Pass ddof=1. np.std(x, axis=1) → [1, 2]: divides by n; np.std(x, axis=1, ddof=1) → [1.15, 2.31]: like torch.std.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/std?tab=animate

np.std(x, axis=1, ddof=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.std, numpy std, standard deviation, ddof, torch.std, variance, statistics, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Row 1 is row 0 times 2. Its np.std is… A) the same  B) 2 times bigger  C) 4 times bigger Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/std.jpg
- Video: frontend/public/reels/numpy/std.mp4


---

# NumPy: subtract

## Title (pick one; first = recommended)

1. np.subtract in 60 seconds: why x - x.mean(axis=1) fails #Shorts  (recommended)
2. numpy subtract with broadcasting, visualized #Shorts
3. Centering rows in NumPy? You need keepdims=True #Shorts

## Description

```
How np.subtract works: x - y is computed element by element, and y broadcasts when shapes line up from the right, so (3, 4) - (4,) gives (3, 4). Subtracting row means fails because (3,) aligns with the 4 columns; keepdims=True gives (3, 1), which broadcasts correctly.

Quiz: x is (3, 4). What does x - x.mean(axis=1) do?
A) Centers each row  B) Centers each column  C) Raises an error
(answer in the video)

Gotcha: Row means need keepdims. x - x.mean(axis=1) → ValueError: (3,4) vs (3,); x - x.mean(axis=1, keepdims=True) → (3, 1) broadcasts → (3, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/subtract?tab=animate

np.subtract(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.subtract, numpy subtract, numpy.subtract, broadcasting, keepdims, mean centering, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). What does x - x.mean(axis=1) do? A) Centers each row  B) Centers each column  C) Raises an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/subtract.jpg
- Video: frontend/public/reels/numpy/subtract.mp4


---

# NumPy: sum

## Title (pick one; first = recommended)

1. np.sum in 60 seconds: does axis=1 sum rows or columns? #Shorts  (recommended)
2. numpy sum visualized: which axis disappears? #Shorts
3. Python sum() vs np.sum() on a 2-D array #Shorts

## Description

```
How np.sum works along an axis: with axis=1 each row of a (2, 3) array collapses into one total, so the result is [3, 12] with shape (2,). The summed axis disappears unless you pass keepdims=True, and Python's built-in sum only adds the rows together.

Quiz: x = np.arange(6.).reshape(2, 3). What is np.sum(x, axis=1)?
A) [3, 5, 7]  B) [3, 12]  C) 15  D) [[3], [12]]
(answer in the video)

Gotcha: Built-in sum adds rows. sum(x) → [3. 5. 7.]: rows added; np.sum(x) → np.float64(15.0): everything.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/sum?tab=animate

np.sum(x, axis=1, keepdims=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.sum, numpy sum, numpy.sum, axis, keepdims, reduction, array shapes, python sum, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(6.).reshape(2, 3). What is np.sum(x, axis=1)? A) [3, 5, 7]  B) [3, 12]  C) 15  D) [[3], [12]] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/sum.jpg
- Video: frontend/public/reels/numpy/sum.mp4


---

# NumPy: swapaxes

## Title (pick one; first = recommended)

1. np.swapaxes in 60 seconds: two axes trade places #Shorts  (recommended)
2. numpy.swapaxes visualized: (3, 4) becomes (4, 3) #Shorts
3. swapaxes vs reshape: same shape, different values #Shorts

## Description

```
How np.swapaxes works: the two chosen axes trade places, so x[j, i] moves to out[i, j] and a (3, 4) array becomes (4, 3). Nothing is copied; the result is a view, and unlike reshape it keeps each column together.

Quiz: What shape does np.swapaxes(x, 0, 1) give for a (3, 4) x?
A) (3, 4)  B) (4, 3)  C) (12,)  D) an error
(answer in the video)

Gotcha: Same shape, different values. x.reshape(4, 3)[0] → [0, 1, 2]; np.swapaxes(x, 0, 1)[0] → [0, 4, 8].

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/swapaxes?tab=animate

np.swapaxes(x, 0, 1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.swapaxes, numpy swapaxes, numpy.swapaxes, transpose, swapaxes vs reshape, array view, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What shape does np.swapaxes(x, 0, 1) give for a (3, 4) x? A) (3, 4)  B) (4, 3)  C) (12,)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/swapaxes.jpg
- Video: frontend/public/reels/numpy/swapaxes.mp4


---

# NumPy: take

## Title (pick one; first = recommended)

1. np.take in 60 seconds: pick whole rows by index #Shorts  (recommended)
2. np.take without axis flattens your array! #Shorts
3. numpy.take visualized: why (3, 4) becomes (2, 4) #Shorts

## Description

```
How np.take works: each index copies a whole slice along the chosen axis, in the order listed, so np.take(x, [2, 0], axis=0) on a (3, 4) array gives a (2, 4) result. Leave out axis and x is flattened first, so the indices become flat positions.

Quiz: x is (3, 4). Shape of np.take(x, [2, 0], axis=0)?
A) (2, 4)  B) (3, 2)  C) (2,)  D) (4, 2)
(answer in the video)

Gotcha: No axis? x is flattened. np.take(x, [5, 0]) → [5, 0]: flat positions; np.take(x, [2, 0], axis=0) → rows 2 and 0, shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/take?tab=animate

np.take(x, indices, axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.take, numpy take, numpy.take, fancy indexing, index selection, array shapes, axis, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). Shape of np.take(x, [2, 0], axis=0)? A) (2, 4)  B) (3, 2)  C) (2,)  D) (4, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/take.jpg
- Video: frontend/public/reels/numpy/take.mp4


---

# NumPy: take_along_axis

## Title (pick one; first = recommended)

1. np.take_along_axis in 60 seconds: each row picks its own columns #Shorts  (recommended)
2. numpy take_along_axis visualized: NumPy's gather #Shorts
3. take_along_axis with argmax fails? Use keepdims=True #Shorts

## Description

```
How np.take_along_axis works: each row of indices lists which columns to read from the same row of x, so the output always takes the shape of indices. Indices must have as many dims as x, so pass keepdims=True to argmax before using it.

Quiz: x is (4, 10), idx is (4, 3). What shape is np.take_along_axis(x, idx, axis=1)?
A) (4, 10)  B) (4, 3)  C) (4, 4, 3)  D) (12,)
(answer in the video)

Gotcha: argmax needs keepdims=True. np.take_along_axis(x, x.argmax(1), 1) → ValueError: dims differ; x.argmax(1, keepdims=True) → shape (3, 1), works.

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/take_along_axis?tab=animate

np.take_along_axis(x, indices, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.take_along_axis, take_along_axis, numpy, gather, argmax, argsort, fancy indexing, keepdims, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (4, 10), idx is (4, 3). What shape is np.take_along_axis(x, idx, axis=1)? A) (4, 10)  B) (4, 3)  C) (4, 4, 3)  D) (12,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/take_along_axis.jpg
- Video: frontend/public/reels/numpy/take_along_axis.mp4


---

# NumPy: tensordot

## Title (pick one; first = recommended)

1. np.tensordot in 60 seconds: axes=1 is matmul #Shorts  (recommended)
2. numpy tensordot visualized: a's tail meets b's head #Shorts
3. Why np.tensordot(a, b) fails on matrices: the default axes=2 #Shorts

## Description

```
How np.tensordot works: the last axes of a are matched with the first axes of b, multiplied and summed away; everything else is kept. With axes=1, (2, 3) and (3, 2) give (2, 2), exactly a @ b. The default is axes=2, which fails on these matrices.

Quiz: Which axes makes np.tensordot(a, b, axes=?) equal a @ b?
A) axes=0  B) axes=1  C) axes=2
(answer in the video)

Gotcha: The default is axes=2. np.tensordot(a, b) → axes=2: shape-mismatch error; np.tensordot(a, b, axes=1) → (2, 2), same as a @ b.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/tensordot?tab=animate

np.tensordot(a, b, axes=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.tensordot, numpy tensordot, tensor contraction, matmul, matrix multiplication, axes, array shapes, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Which axes makes np.tensordot(a, b, axes=?) equal a @ b? A) axes=0  B) axes=1  C) axes=2 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/tensordot.jpg
- Video: frontend/public/reels/numpy/tensordot.mp4


---

# NumPy: tile

## Title (pick one; first = recommended)

1. np.tile in 60 seconds: [1, 2] becomes [1, 2, 1, 2] #Shorts  (recommended)
2. np.tile vs np.repeat: whole block or each element? #Shorts
3. numpy.tile visualized: copies laid like floor tiles #Shorts

## Description

```
How np.tile works: it treats x as one block and lays whole copies side by side, reps times along each axis. np.tile(x, (2, 2)) turns a (2, 2) array into (4, 4). It is torch's x.repeat, while np.repeat copies each element in place.

Quiz: What is np.tile([1, 2], 2)?
A) [1, 1, 2, 2]  B) [1, 2, 1, 2]  C) [[1, 2], [1, 2]]
(answer in the video)

Gotcha: np.repeat repeats each element. np.tile([1, 2], 2) → [1, 2, 1, 2]: the whole block; np.repeat([1, 2], 2) → [1, 1, 2, 2]: each element.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/tile?tab=animate

np.tile(x, (2, 2))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.tile, numpy tile, np.repeat, torch repeat, array shapes, copy, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.tile([1, 2], 2)? A) [1, 1, 2, 2]  B) [1, 2, 1, 2]  C) [[1, 2], [1, 2]] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/tile.jpg
- Video: frontend/public/reels/numpy/tile.mp4


---

# NumPy: trace

## Title (pick one; first = recommended)

1. np.trace in 60 seconds: sum the diagonal #Shorts  (recommended)
2. numpy.trace visualized: 0 + 4 + 8 = 12 #Shorts
3. np.trace on a batch of matrices: the axis trap #Shorts

## Description

```
How np.trace works: it walks the main diagonal from the top-left corner and adds up what it lands on, so a 3 by 3 arange gives 0 + 4 + 8 = 12. Both axes are summed away and the result is a scalar of shape (). For a batch of matrices, pass axis1=1, axis2=2, since the default traces axes 0 and 1.

Quiz: What is the shape of np.trace(x) for a (3, 3) array?
A) (3,)  B) (3, 3)  C) ()  D) (1,)
(answer in the video)

Gotcha: Batches need axis1 and axis2. np.trace(X) → X is (10, 4, 4): gives (4,); np.trace(X, axis1=1, axis2=2) → one trace per matrix, (10,).

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/trace?tab=animate

np.trace(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.trace, numpy trace, matrix trace, diagonal sum, linear algebra, numpy, array shapes, scalar, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is the shape of np.trace(x) for a (3, 3) array? A) (3,)  B) (3, 3)  C) ()  D) (1,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/trace.jpg
- Video: frontend/public/reels/numpy/trace.mp4


---

# NumPy: transpose

## Title (pick one; first = recommended)

1. np.transpose in 60 seconds: rows become columns #Shorts  (recommended)
2. numpy.transpose visualized: what the axes list really means #Shorts
3. Why .T does nothing on a 1-D NumPy array #Shorts

## Description

```
How np.transpose works: the axes list says which input axis each output axis comes from, so axes=(1, 0) turns a (2, 3) matrix into (3, 2) and x[i, j] moves to out[j, i]. With no axes, NumPy reverses every axis, so (2, 3, 4) becomes (4, 3, 2); on a 1-D array .T changes nothing.

Quiz: x has shape (2, 3, 4). What is the shape of x.T?
A) (3, 2, 4)  B) (2, 4, 3)  C) (4, 3, 2)  D) (4, 2, 3)
(answer in the video)

Gotcha: .T on 1-D does nothing. v.T → still shape (3,); v[:, np.newaxis] → a column, shape (3, 1).

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/transpose?tab=animate

np.transpose(x, (1, 0))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.transpose, numpy transpose, .T, axes, permute, newaxis, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (2, 3, 4). What is the shape of x.T? A) (3, 2, 4)  B) (2, 4, 3)  C) (4, 3, 2)  D) (4, 2, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/transpose.jpg
- Video: frontend/public/reels/numpy/transpose.mp4


---

# NumPy: tril

## Title (pick one; first = recommended)

1. np.tril in 60 seconds: keep the lower triangle #Shorts  (recommended)
2. np.tril with k=-1 visualized: how many cells survive? #Shorts
3. np.tril on a 1-D array returns a matrix?! #Shorts

## Description

```
How np.tril works: it keeps every cell whose column minus row is at most k and sets the rest to 0, so the shape never changes. With k=-1 on a (4, 4) matrix the main diagonal is cut too, leaving 6 cells. A 1-D input of length n is first copied into every row of an (n, n) matrix.

Quiz: x is (4, 4). How many cells does np.tril(x, k=-1) keep?
A) 4  B) 6  C) 10  D) 16
(answer in the video)

Gotcha: A 1-D input becomes a matrix. np.tril(np.arange(4.)) → shape (4, 4), not (4,); torch.tril(torch.arange(4.)) → an error in torch.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/tril?tab=animate

np.tril(x, k=-1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.tril, numpy tril, lower triangular, causal mask, np.triu, numpy, array shapes, diagonal offset, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (4, 4). How many cells does np.tril(x, k=-1) keep? A) 4  B) 6  C) 10  D) 16 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/tril.jpg
- Video: frontend/public/reels/numpy/tril.mp4


---

# NumPy: triu

## Title (pick one; first = recommended)

1. np.triu in 60 seconds: keep the upper triangle #Shorts  (recommended)
2. np.triu on a 1-D array gives a 4x4 matrix?! #Shorts
3. numpy.triu with k=1 visualized, cell by cell #Shorts

## Description

```
How np.triu works: a cell keeps its value when its column is at least its row plus k, and every other cell becomes 0. The shape never changes, (4, 4) stays (4, 4), but a 1-D input of length n is first turned into an (n, n) matrix.

Quiz: What is the shape of np.triu(np.arange(4.))?
A) (4,)  B) (4, 4)  C) (1, 4)  D) an error
(answer in the video)

Gotcha: 1-D input becomes a square. np.triu(np.arange(4.)) → shape (4, 4), not an error; torch.triu(torch.arange(4.)) → error: needs 2 dimensions.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/triu?tab=animate

np.triu(x, k=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.triu, numpy triu, numpy.triu, upper triangular, causal mask, array shapes, numpy, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is the shape of np.triu(np.arange(4.))? A) (4,)  B) (4, 4)  C) (1, 4)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/triu.jpg
- Video: frontend/public/reels/numpy/triu.mp4


---

# NumPy: unique

## Title (pick one; first = recommended)

1. np.unique in 60 seconds: drop duplicates, then sort #Shorts  (recommended)
2. numpy unique visualized: why the result is always 1-D #Shorts
3. np.unique is sorted, not first-appearance order! #Shorts

## Description

```
How np.unique works: it pools every element, drops the duplicates and sorts what is left, so [3, 1, 3, 2, 1] gives [1, 2, 3] with shape (3,). The result is always 1-D, even for a 2-D input, unless you pass axis=0 to get the distinct rows.

Quiz: What is np.unique(np.array([3, 1, 3, 2, 1]))?
A) [3, 1, 2]  B) [1, 2, 3]  C) [1, 1, 2, 3, 3]  D) [2, 1, 2]
(answer in the video)

Gotcha: Unique rows? Pass axis=0. np.unique(pts) → flattened: loose numbers, 1-D; np.unique(pts, axis=0) → distinct rows, shape (M, 2).

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/unique?tab=animate

np.unique(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.unique, numpy unique, distinct values, remove duplicates, sorting, axis=0, array shapes, numpy tutorial, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.unique(np.array([3, 1, 3, 2, 1]))? A) [3, 1, 2]  B) [1, 2, 3]  C) [1, 1, 2, 3, 3]  D) [2, 1, 2] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/unique.jpg
- Video: frontend/public/reels/numpy/unique.mp4


---

# NumPy: var

## Title (pick one; first = recommended)

1. np.var in 60 seconds: double the data, 4x the variance #Shorts  (recommended)
2. numpy.var visualized: average squared distance from the mean #Shorts
3. np.var vs torch.var: why the numbers differ (ddof) #Shorts

## Description

```
How np.var works: for each row it finds the mean, squares every value's distance from it, and averages the squares, so doubling the data multiplies the variance by 4. The reduced axis disappears: (2, 4) with axis=1 gives (2,). np.var divides by n by default; pass ddof=1 to match torch.var.

Quiz: Row 1 is row 0 times 2. Its np.var is…
A) the same  B) 2 times bigger  C) 4 times bigger
(answer in the video)

Gotcha: Match torch.var? Pass ddof=1. np.var(x, axis=1) → [1, 4]: divides by n; np.var(x, axis=1, ddof=1) → [1.33, 5.33]: like torch.var.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/var?tab=animate

np.var(x, axis=1, ddof=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.var, numpy var, variance, ddof, torch.var, standard deviation, statistics, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Row 1 is row 0 times 2. Its np.var is… A) the same  B) 2 times bigger  C) 4 times bigger Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/var.jpg
- Video: frontend/public/reels/numpy/var.mp4


---

# NumPy: vstack

## Title (pick one; first = recommended)

1. np.vstack in 60 seconds: stack arrays on top of each other #Shorts  (recommended)
2. np.vstack vs np.concatenate: (2, 3) or (6,)? #Shorts
3. np.vstack visualized: rows add up #Shorts

## Description

```
How np.vstack works: the rows of b go right under the rows of a, so two (2, 3) arrays give (4, 3) and the column counts must match. With 1-D inputs each vector becomes one row, so two length-3 vectors give (2, 3), while np.concatenate gives a flat (6,).

Quiz: Shape of np.vstack([a, b]) for two length-3 vectors?
A) (6,)  B) (2, 3)  C) (3, 2)  D) (1, 6)
(answer in the video)

Gotcha: 1-D? vstack makes rows. np.vstack([a, b]) → 1-D a, b: shape (2, 3); np.concatenate([a, b]) → 1-D a, b: shape (6,).

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/vstack?tab=animate

np.vstack([a, b])

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.vstack, numpy vstack, vertical stack, np.concatenate, stack arrays, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Shape of np.vstack([a, b]) for two length-3 vectors? A) (6,)  B) (2, 3)  C) (3, 2)  D) (1, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/vstack.jpg
- Video: frontend/public/reels/numpy/vstack.mp4


---

# NumPy: where

## Title (pick one; first = recommended)

1. np.where in 60 seconds: if/else for every element #Shorts  (recommended)
2. numpy.where visualized: True takes x, False takes y #Shorts
3. np.where with one argument returns indices! #Shorts

## Description

```
How np.where works: where cond is True the result takes the value from x, where it is False from y. cond, x and y broadcast together, lined up from the right, so (2, 4), (2, 4) and (4,) give a (2, 4) result.

Quiz: c = [True, False]. What is np.where(c, [1, 2], [8, 9])?
A) [1, 2]  B) [1, 9]  C) [8, 2]
(answer in the video)

Gotcha: One argument? You get indices. np.where(cond, x, y) → values, shape (2, 4); np.where(cond) → a tuple of index arrays.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/where?tab=animate

np.where(cond, x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.where, numpy where, numpy.where, conditional selection, broadcasting, boolean mask, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: c = [True, False]. What is np.where(c, [1, 2], [8, 9])? A) [1, 2]  B) [1, 9]  C) [8, 2] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/where.jpg
- Video: frontend/public/reels/numpy/where.mp4


---

# NumPy: zeros

## Title (pick one; first = recommended)

1. np.zeros in 60 seconds: shape in, zeros out #Shorts  (recommended)
2. Why np.zeros(2, 3) raises a TypeError #Shorts
3. np.zeros default dtype: float64, not float32 #Shorts

## Description

```
How np.zeros works: you pass only a shape, and every cell of the new array is 0. The default dtype is float64 (torch.zeros gives float32). Pass the shape as one tuple: np.zeros(2, 3) treats 3 as a dtype and raises a TypeError.

Quiz: What dtype does np.zeros((2, 3)) give?
A) int64  B) float32  C) float64
(answer in the video)

Gotcha: The shape is one tuple. np.zeros(2, 3) → TypeError: 3 is not a dtype; np.zeros((2, 3)) → shape (2, 3).

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/zeros?tab=animate

np.zeros((2, 3))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.zeros, numpy zeros, numpy.zeros, float64, dtype, array creation, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What dtype does np.zeros((2, 3)) give? A) int64  B) float32  C) float64 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/zeros.jpg
- Video: frontend/public/reels/numpy/zeros.mp4


---

# NumPy: zeros_like

## Title (pick one; first = recommended)

1. np.zeros_like in 60 seconds: same shape, same dtype #Shorts  (recommended)
2. np.zeros_like vs np.zeros: the dtype trap #Shorts
3. numpy.zeros_like visualized: values ignored, shape copied #Shorts

## Description

```
How np.zeros_like works: it reads only x's shape and dtype, ignores its values, and returns a fresh array of zeros. A (2, 3) array gives (2, 3) zeros, and an int64 input gives int64 zeros, so pass dtype=float if you need floats.

Quiz: x = np.arange(6) (int64). What is the dtype of np.zeros_like(x)?
A) float64  B) int64  C) float32  D) bool
(answer in the video)

Gotcha: Int in, int zeros out. np.zeros_like(x) → int64 when x is int64; np.zeros_like(x, dtype=float) → float64 zeros.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/zeros_like?tab=animate

np.zeros_like(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.zeros_like, numpy zeros_like, np.zeros, dtype, int64, array creation, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(6) (int64). What is the dtype of np.zeros_like(x)? A) float64  B) int64  C) float32  D) bool Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/zeros_like.jpg
- Video: frontend/public/reels/numpy/zeros_like.mp4
