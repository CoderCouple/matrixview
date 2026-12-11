# Matplotlib: bar

## Title (pick one; first = recommended)

1. matplotlib ax.bar in 60 seconds: one value, one bar #Shorts  (recommended)
2. How many bars does ax.bar draw? matplotlib visualized #Shorts
3. Why ax.bar([3, 7, 2]) raises TypeError #Shorts

## Description

```
How matplotlib's ax.bar works: every value in height becomes one rectangle, centred on its x position and width data units wide (0.8 by default), measured up from 0. Five values give five bars. ax.bar needs both arguments: x positions first, then heights.

Quiz: ax.bar(range(5), [3, 7, 2, 5, 4]) draws how many rectangles?
A) 1  B) 5  C) 7  D) 21
(answer in the video)

Gotcha: x first, then height. ax.bar([3, 7, 2]) → TypeError: height missing; ax.bar(range(3), [3, 7, 2]) → x positions, then heights.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/basic-plots/bar?tab=animate

fig, ax = plt.subplots()
ax.bar(range(len(height)), height, width=0.8)

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib bar chart, ax.bar, bar chart python, matplotlib, data visualization, plt.subplots, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.bar(range(5), [3, 7, 2, 5, 4]) draws how many rectangles? A) 1  B) 5  C) 7  D) 21 Comment your answer before you watch to the end!
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/bar.jpg
- Video: frontend/public/reels/mpl/bar.mp4


---

# Matplotlib: hist

## Title (pick one; first = recommended)

1. matplotlib ax.hist in 60 seconds: values become bins #Shorts  (recommended)
2. How tall is the tallest bar? matplotlib histogram visualized #Shorts
3. Histogram bin edges: which bin does 3 go to? #Shorts

## Description

```
How matplotlib's ax.hist works: the data's range is split into equal bins and each bar counts the values in its bin, so ten values with bins=4 give four bars whose heights add up to ten. Bins are half open: a value on an edge goes to the right-hand bin, and only the last bin includes its right edge.

Quiz: x = [1, 2, 2, 3, 3, 3, 4, 4, 5, 9], ax.hist(x, bins=4). How tall is the tallest bar?
A) 3  B) 4  C) 5  D) 10
(answer in the video)

Gotcha: Edges go to the right. np.histogram([3], bins=[1, 3, 5]) → 3 lands in [3, 5).

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/distributions/hist?tab=animate

fig, ax = plt.subplots()
ax.hist(x, bins=4)

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib histogram, ax.hist, histogram python, bins, np.histogram, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: x = [1, 2, 2, 3, 3, 3, 4, 4, 5, 9], ax.hist(x, bins=4). How tall is the tallest bar? A) 3  B) 4  C) 5  D) 10 Comment your answer before you watch to the end!
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/hist.jpg
- Video: frontend/public/reels/mpl/hist.mp4


---

# Matplotlib: imshow

## Title (pick one; first = recommended)

1. matplotlib imshow in 60 seconds: one value, one cell #Shorts  (recommended)
2. Where does Z[0, 0] go in imshow? matplotlib visualized #Shorts
3. imshow origin='lower' explained #Shorts

## Description

```
How matplotlib's ax.imshow works: a 2-D array becomes a grid of coloured cells, one per value, with row 0 at the top like a matrix. The colour map turns small values dark and large values bright. Pass origin='lower' to put row 0 at the bottom.

Quiz: Z = np.arange(12).reshape(3, 4), ax.imshow(Z). Which value sits in the top-left cell?
A) Z[0, 0]  B) Z[2, 0]  C) Z[0, 3]  D) Z[2, 3]
(answer in the video)

Gotcha: Row 0 is on top. ax.imshow(Z) → row 0 at the top; ax.imshow(Z, origin='lower') → row 0 at the bottom.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/grids-images/imshow?tab=animate

fig, ax = plt.subplots()
ax.imshow(Z, cmap='viridis')

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib imshow, ax.imshow, heatmap python, colormap, viridis, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: Z = np.arange(12).reshape(3, 4), ax.imshow(Z). Which value sits in the top-left cell? A) Z[0, 0]  B) Z[2, 0]  C) Z[0, 3]  D) Z[2, 3] Comment your answer before you watch to the end!
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/imshow.jpg
- Video: frontend/public/reels/mpl/imshow.mp4
