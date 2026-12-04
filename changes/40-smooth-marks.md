## Changelog
- **Smooth marks:** lines, arrows, ellipses, click markers and badges now have anti-aliased (smooth) edges in the preview, clipboard and every export; boxes and highlights stay crisp.

## Learning
Anti-aliasing by supersampling (card 40)
A computer screen is a grid of square pixels, so a slanted line drawn with "this pixel is on or off" looks like a staircase. Anti-aliasing fixes that by letting edge pixels be in-between shades. Supersampling is one simple way: draw the marks on a canvas 4 times bigger, then shrink it back, so each final pixel is the average of a 4x4 block. A block half covered by the line becomes half red. Horizontal and vertical edges that sit exactly on pixel borders stay sharp, because each block is fully in or fully out. Big images use a smaller factor so the enlarged canvas never gets too large for memory.
