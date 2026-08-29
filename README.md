# Image Slideshow

Quick python script I made to do an image slideshow for all images recursively under a root directory.
`feh` is used to do the slideshow, so it needs to be pre-installed.

I was trying to solve for a case where a lot of photos were from the same day (or the immediate next, post midnight shenanigans). If you just randomly sample the whole set,
those days end up getting over-represented. So, I binned the photos by date and then took the sqrt of their counts so that the gap between the most frequent and least frequent
date decreases.

The date is sampled using the above heuristic. Once the date is selected the image within that date is selected via a uniform distribution.

## To-Dos:

- Refactoring: Better separation of concerns in the functions.
- Better argparse arguments.
- Dependencies like `feh` should have a documented way of set up.
