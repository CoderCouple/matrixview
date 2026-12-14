# Matplotlib: colorbar

## Title (pick one; first = recommended)

1. matplotlib colorbar in 60 seconds: the key is an axes #Shorts  (recommended)
2. How many axes after fig.colorbar? matplotlib visualized #Shorts
3. Why plt.colorbar() says no mappable was found #Shorts

## Description

```
How matplotlib's fig.colorbar works: it adds a second, narrow axes beside the plot that shows the colormap from min to max of the data, taking its room from the axes you pass. It needs a mappable such as the image returned by imshow. With nothing colour-mapped, plt.colorbar() raises a RuntimeError.

Quiz: im = ax.imshow(Z), then fig.colorbar(im, ax=ax). How many axes are in the figure?
A) 1  B) 2  C) 3  D) 6
(answer in the video)

Gotcha: Keep the mappable. plt.colorbar() → RuntimeError: no mappable; fig.colorbar(im, ax=ax) → im = ax.imshow(Z).

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/colour/colorbar?tab=animate

fig, ax = plt.subplots()
im = ax.imshow(Z, cmap='viridis')
fig.colorbar(im, ax=ax)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib colorbar, fig.colorbar, imshow, colormap, viridis, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: im = ax.imshow(Z), then fig.colorbar(im, ax=ax). How many axes are in the figure? A) 1  B) 2  C) 3  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/colorbar.jpg
- Video: frontend/public/reels/mpl/colorbar.mp4
