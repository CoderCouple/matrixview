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

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib imshow, ax.imshow, heatmap python, colormap, viridis, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: Z = np.arange(12).reshape(3, 4), ax.imshow(Z). Which value sits in the top-left cell? A) Z[0, 0]  B) Z[2, 0]  C) Z[0, 3]  D) Z[2, 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/imshow.jpg
- Video: frontend/public/reels/mpl/imshow.mp4
