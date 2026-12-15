# How Match Cut was made

**Source.** The Art Institute of Chicago's [public data on Hugging Face](https://huggingface.co/datasets/art-institute-of-chicago/api-data), file `artworks.parquet`, downloaded Dec. 15, 2026. Titles, artists, dates and subject tags are the museum's and are offered under CC0. The site does not reproduce the museum's descriptions. Pictures load from the museum's own image server, as it prefers; only works the museum marks as public domain are included.

**Which works.** 59,179 works are in the public domain and have an image. The scripts scored them on whether the museum boosts them, has them on view or has written about them, and on whether people look at them, then took the top works within a quota for each type (720 paintings, 470 prints, 210 drawings and watercolors, and so on). No artist could supply more than 22 works of one type. That gave 2,085 works; 2,054 had an image that could be read. Images were downloaded one at a time with a second between each, at the 843-pixel size the museum recommends. This is a sample tilted toward famous work. It does not represent the whole collection.

**Finding details.** [OWLv2](https://huggingface.co/google/owlv2-base-patch16-ensemble), an open-vocabulary object detector, searched every picture for a fixed list of nameable things (the list is in `build/3_detect.py`). Finds scoring under 0.25, very small ones and near-duplicates were dropped, along with six words that proved too vague or too often wrong.

**Second check.** [SigLIP 2](https://huggingface.co/google/siglip2-base-patch16-224) saw each cropped detail on its own and compared it with every word on the list plus a set of decoys such as "bush," "sleeve" and "human knee." The lower the detector's score, the fewer rival words were allowed to beat the chosen one. Exact thresholds are in `build/5_filter.py`.

**Review.** Claude, the AI model that built the site, looked at thumbnails of about 3,300 of the 4,750 surviving details and struck 490. Faces, hands, feet and beards were only spot-checked. No art historian has reviewed the labels, and some are wrong.

**Choosing the match.** For each detail, every other detail with the same word is scored:

    0.6 × DINOv2 similarity + 0.4 × SigLIP similarity
    + 0.05 if it is in a different department
    + 0.05 if it is 100 or more years apart
    + 0.03 if it is a different type of object
    + 0.05 for each way out of the other work, up to four
    − 0.025 for each time that work has already been chosen
    − 1 if it is by the same artist

The top four are kept. The site uses the best one not already on your trail.

**Ideas.** These group the museum's own subject tags: "city life," for example, is its "urban life" tag. The grouping is in `build/6_export.py`. Matches are random among works sharing the tag, with the same adjustments for department, century and artist. Nothing visual goes into them.

**Not affiliated with the Art Institute of Chicago.**
