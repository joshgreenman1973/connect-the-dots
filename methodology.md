# How Connect the Dots was made

**Source.** The Art Institute of Chicago's [public data on Hugging Face](https://huggingface.co/datasets/art-institute-of-chicago/api-data), file `artworks.parquet`, downloaded Dec. 15, 2026. Titles, artists, dates and subject tags are the museum's and are offered under CC0. The longer texts under “More about this work” are the museum's own, offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and credited where they appear. Pictures load from the museum's own image server, as it prefers; only works the museum marks as public domain are included.

**Which works.** 59,179 works are in the public domain and have an image. The scripts scored them on whether the museum boosts them, has them on view or has written about them, and on whether people look at them, then took the top works within a quota for each type (720 paintings, 470 prints, 210 drawings and watercolors, and so on). No artist could supply more than 22 works of one type. That gave 2,085 works; 2,054 had an image that could be read. Images were downloaded one at a time with a second between each, at the 843-pixel size the museum recommends. A second pass added 473 works whose titles name kinds of people the first group was short on: farmers, workers, miners, presidents, beggars, musicians and others (`build/1b_people.py`). A third pass looked at 574 more works, mostly street scenes, coaches and still lifes, and kept the 217 that showed something from the second search below. It was meant to be larger, but the museum's image server began refusing downloads and the script stopped. This is a sample tilted toward famous work. It does not represent the whole collection.

**Finding details.** [OWLv2](https://huggingface.co/google/owlv2-base-patch16-ensemble), an open-vocabulary object detector, searched every picture for a fixed list of nameable things (the list is in `build/3_detect.py`). Finds scoring under 0.25, very small ones and near-duplicates were dropped, along with six words that proved too vague or too often wrong.

**Second check.** [SigLIP 2](https://huggingface.co/google/siglip2-base-patch16-224) saw each cropped detail on its own and compared it with every word on the list plus a set of decoys such as "bush," "sleeve" and "human knee." The lower the detector's score, the fewer rival words were allowed to beat the chosen one. Exact thresholds are in `build/5_filter.py`.

**Review.** Claude, the AI model that built the site, looked at thumbnails of about 4,100 of the 5,777 surviving details and struck 682, plus 19 of about 950 later found in the 217 added works. Faces, hands, feet and beards were only spot-checked. No art historian has reviewed the labels, and some are wrong.

**Second search.** The first list had no streetlights, bicycles or particular fruit, so `build/12_things.py` searched 3,088 pictures again for 320 more things, with one to three wordings each. `build/13_things_check.py` ranked each find against the full list. This search was wrong far more often than the first, so nothing from it was used automatically. Claude looked at the roughly 4,200 strongest finds and picked 917 (`build/things_keep.json`); 761 were added, and the rest overlapped details already found. Words with fewer than four works behind them were dropped, which is why there are no tulips or bagpipes. Things the models couldn't reliably tell apart share a label, such as "plum or fig" and "harp or lyre." Where a specific word and a vaguer one land on the same spot, such as "top hat" and "hat," the specific one wins. For any of these words, other examples in the collection will have been missed.

**Overlapping words.** Where a picture has the specific thing, the vaguer word isn't offered too: a work with a top hat doesn't also offer "hat." The pairs are listed under `VAGUE` in `build/6_export.py`.

**Openings.** The site opens on one of 66 works. Claude looked at 130 candidates next to their first matches and kept the ones where the matches were clear and varied (`build/openings.json`). The other works turn up only as matches. About 350 of them are never the match for a named detail or idea, so they appear only through color, brushwork, pose, artist, date, place or donor.

**People.** Who is pictured comes only from the museum's titles, subject tags and alt text, searched for about 45 kinds of people (the patterns are in `build/roles.py`). Nothing is inferred from a face. The same detector then proposed one outline per person, 1,667 in all. Claude looked at every one, kept 688 and redrew 128 outlines by hand where the detector had picked the wrong figure or only part of it. A missing label means nothing: the records don't name everyone. Some categories are broad. "A king or emperor" covers pharaohs and Mughal rulers, and includes the actor David Garrick as King Lear.

<a id="symbols"></a>**Saints, gods and symbols.** A title can say that a picture shows a knight, Death and the devil. It doesn't say which is which, and the detector sometimes guessed wrong. So Claude went through parts of ten out-of-copyright books on iconography, looked at 329 works whose titles or museum notes suggested a saint, god, spirit or symbol, and marked what it found in 188 of them by eye: 135 figures and 122 symbols (`build/iconography.py`). None of the books was read cover to cover. The saints' names come from the titles and the museum's notes or from attributes the books describe, such as Jerome's lion. The Buddha and bodhisattvas, which used to share a label, are now told apart by the museum's titles and by dress. A label needs at least three works.

The books:

- [Clara Erskine Clement, *A Handbook of Christian Symbols* (1886)](https://archive.org/details/handbookofchrist00wate): most of the section on symbols, pp. 1–23, and several saints
- [Margaret Tabor, *The Saints in Art* (1908)](https://archive.org/details/saintsinartwitht00taborich): entries for the saints named here, and the index of emblems
- [Anna Jameson, *Sacred and Legendary Art*](https://archive.org/details/sacredlegendarya01jameuoft): passages on Jerome, Mary Magdalene, George, Sebastian and the evangelists
- [Anna Jameson, *Legends of the Madonna*](https://archive.org/details/legendsofmadonna00jameuoft): the passage on the three kings
- [Elizabeth Haig, *The Floral Symbolism of the Great Masters* (1913)](https://archive.org/details/floralsymbolismo00haiguoft): passages on the lily and other flowers and fruit
- [Adolphe Didron, *Christian Iconography*, vol. 2](https://archive.org/details/christianiconogr02didruoft): passages on the devil and Death
- [Francis Douce, *The Dance of Death* (1833)](https://archive.org/details/danceofdeathexhi00holbuoft): passages on how Death is shown
- [Alice Getty, *The Gods of Northern Buddhism* (1914)](https://archive.org/details/northernbuddhism00gettuoft): passages on Buddhas, bodhisattvas and hand positions
- [T. A. Gopinatha Rao, *Elements of Hindu Iconography* (1914)](https://archive.org/details/cu31924071128825): passages on Shiva, Vishnu, Durga and Ganesha
- [Henri Joly, *Legend in Japanese Art* (1908)](https://archive.org/details/legendinjapanese00jolyuoft): entries on ghosts and on symbols

These books are more than a century old. Claude used them for who carries what, not for their opinions, and wrote the short explanations (`build/why.json`) in its own words. A symbol can mean different things in different places; the site gives only the most common meaning.

**Ways of making a picture.** Claude also searched the pictures for 15 habits of artists that a specialist would look for, such as a figure seen from behind, a picture within a picture, a praying donor, a vanishing point and a printmaker's monogram. SigLIP 2 ranked the pictures against a description of each, Claude looked at the strongest candidates and outlined 164 examples by hand (`CONV` in `build/iconography.py`). Plenty of other examples in the collection will have been missed. The short explanations are in Claude's words. Sources for them include the Metropolitan Museum on [Dürer's *Melencolia I*](https://www.metmuseum.org/perspectives/melencolia-i) and on the [Virgin of Tenderness](https://www.metmuseum.org/art/collection/search/474336), the Royal Collection on [state portraits](https://www.rct.uk/collection/stories/a-history-of-state-portraits), the University of St Andrews on [perspective](https://mathshistory.st-andrews.ac.uk/HistTopics/Art/), ZKM on [Aby Warburg and moving drapery](https://zkm.de/en/node/3031) and Scholastic Art on [Dürer's monogram](https://art.scholastic.com/issues/2024-25/090124/durers-copyright-drama.html). The lines on coin profiles, contrapposto and figures seen from behind rest on Claude's general knowledge.

**Corrected names.** The detector called almost anything with wings or bare skin an angel. Claude looked at all 196 “angels” and sorted them into angels, putti, Cupid and mistakes; 85 are still called angels. “Jesus” is split into six labels by the part of the story shown: baby Jesus, Jesus in life, the suffering Jesus, Jesus on the cross, the dead Jesus and Jesus in glory. The museum's records named Jesus or Mary in about 100 works where the detector had found neither or only one of them, so Claude outlined the missing figures by eye. A few too small or faint to be sure of were left out. Several horses turned out to be donkeys, and one was a cow. Some spears are staffs or flagpoles, so that label is now “spear or staff.” The corrections are listed in `build/names.py`. A few works whose only label was wrong dropped out.

**Series, studies and movements.** “From the same series or set” covers parts of one print series, book, altarpiece or pair. “Another version” covers studies and finished works, and separate impressions of one print. Claude grouped these by hand from the titles and the museum's notes (`build/sets.py`). Movements are the museum's style tags. A tag is used only if it names a movement and the work's date falls within rough limits for that movement, set in `build/9_extras.py`, because the museum's tags sometimes stretch a term: Rembrandt and Poussin are tagged “Renaissance.”

**Choosing the match.** For each detail except faces, every other detail with the same word is scored:

    0.6 × DINOv2 similarity + 0.4 × SigLIP similarity
    + 0.05 if it is in a different department
    + 0.05 if it is 100 or more years apart
    + 0.03 if it is a different type of object
    + 0.07 for each way out of the other work, up to four
    − 0.12 if the other work has only one
    − 0.025 for each time that work has already been chosen
    − 1 if it is by the same artist

The top four are kept. The site uses the best one not already on your trail.

**Faces.** A separate pass (`build/11_faces.py`) looks for faces with OpenCV's YuNet detector and adds masks, carvings and profiles that only OWLv2 found: 1,650 in all, of which Claude struck 60 by eye. Each is cropped with its hair and head covering, turned to black and white so paper color doesn't count, and compared with every other face by three models: DINOv2, SigLIP 2 and, at about a third of the weight, OpenCV's SFace. SFace was built for photographs and is less reliable on drawings. Faces turned at different angles are marked down. Likeness decides the match; century, department and how often a face has been used only break near-ties. Up to five faces per work are kept. This compares pictures of faces. It doesn't say who anyone is, or that two sitters are related.

**Ideas.** These group the museum's own subject tags: "city life," for example, is its "urban life" tag. The grouping is in `build/6_export.py`. Matches are random among works sharing the tag, with the same adjustments for department, century and artist. Nothing visual goes into them.

**Color.** `build/10_color.py` shrinks every picture to 64 squares along its longer side and packs them all into `color.jpg`. The page converts those squares to CIELAB, where distance roughly tracks what the eye sees, and finds the nearest color in a work by someone else. Near-ties go to a square that sits in a patch of that color.

**Brushwork.** Every picture is also cut into larger squares, 14 along its longer side. For each, the scripts record 15 numbers describing texture. Those come from early layers of the VGG-16 vision model, run on a black-and-white, contrast-evened copy so that color plays no part, plus one for contrast. The site finds the nearest texture in the same kind of object.

Color and brushwork both work from the museum's photographs, so lighting, varnish and camera count along with the paint.

**Pose.** RT-DETR finds people and ViTPose marks 17 joints on each. Figures with too few visible joints are dropped. The rest are scaled to the same size and compared by the positions of their joints. Only pairs closer than a set distance are linked (`build/9_extras.py`). The models were trained on photographs and misread some painted and carved bodies.

**Another work.** Artist, year, place and donor come straight from the museum's records. "From 1877" means both works are dated to that single year. "A century earlier" needs dates within a four-year range or tighter, and means the midpoint of its dates falls within six years of exactly 100 years before. Donor names are pulled from the credit line.

**Not affiliated with the Art Institute of Chicago.**
