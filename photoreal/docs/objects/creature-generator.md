# Creature generator

In progress: a world in, its animals and plants out, moving. Code: `photoreal/tools/objects/creature-generator/`.

## Research

Labels: SEARCH = a search summary or abstract was seen, not the full text. PRIOR = from memory, not checked. READ = our own repository, read. No paper was read in full for this job.

| Source | What we took | Label |
|---|---|---|
| [Hecker and others 2008, Spore](https://chrishecker.com/Real-time_Motion_Retargeting_to_Highly_Varied_User-Created_Morphologies) | bodies unknown when the movement is made: movement becomes goals for each body, met by inverse kinematics. We go one step further: no authored clip at all | SEARCH |
| [Sims 1994, evolved creatures](https://www.cs.swarthmore.edu/~meeden/DevelopmentalRobotics/sims.pdf) | one instruction used again for repeated parts; measure decides who stays | SEARCH |
| [Coros and others 2011, simulated quadrupeds](https://www.cs.ubc.ca/~van/papers/2011-TOG-quadruped/paper.pdf) | gait as a table of moments, a bending back, foot aims; offline teacher only | SEARCH |
| [Raibert and Hodgins 1991](https://www.cs.princeton.edu/courses/archive/spr01/cs598b/papers/raibert91.pdf) | hopping on one leg as the simplest runner | SEARCH |
| [Megaro and others 2015](https://la.disneyresearch.com/wp-content/uploads/Interactive-Design-of-3D-Printable-Robotic-Creatures-Paper.pdf) | stable movement found for two, four or five legs from the body alone | SEARCH |
| [Srinivasan and Ruina 2006](https://doi.org/10.1038/nature04113) | walking and running fall out of least work: our search over footfall orders does the same with a simple cost | SEARCH |
| [Alexander and Jayes, dynamic similarity](https://pmc.ncbi.nlm.nih.gov/articles/PMC1571302) | stride and time on the ground from speed2 / (g x hip height); walk to run near one value for all sizes | SEARCH |
| [Donelan and Kram 1997](https://www.sfu.ca/locomotionlab/assets/dynsimwalk1997.pdf) | the same time on the ground at the same number in a quarter to full pull | SEARCH |
| [Hutchinson and others 2006, elephants](https://cob.silverchair.com/jeb/article/209/19/3812/16362/The-locomotor-kinematics-of-Asian-and-African) | the heavy always keep a foot down: our `stout` | SEARCH |
| [Nishii 2000, insects and energy](https://doi.org/10.1007/s004220000175) and [cockroach gaits](https://pmc.ncbi.nlm.nih.gov/articles/PMC5719566) | wave when slow, tripod when fast; a check on what our search finds for six legs | SEARCH |
| [Bennett and Taylor 1995](https://www.nature.com/articles/378056a0.pdf) and [the 2024 kangaroo study](https://elifesciences.org/articles/96437) | spring in the legs gives most of the rise and fall back at a run | SEARCH |
| [Aristidou and Lasenby 2011, FABRIK](https://www.andreasaristidou.com/FABRIK) | the usual many-joint solver; we did not take it, because it remembers and iterates freely. Ours folds a limb along one number inside its ranges, so the answer is unique and has no history | SEARCH |
| [Hu and others 2009, slithering](https://pmc.ncbi.nlm.nih.gov/articles/PMC2700932) | grip sideways and slip along: the body runs down its own track | SEARCH |
| [Biewener 1983](https://biewenerlab.oeb.harvard.edu/publications/allometry-quadrupedal-locomotion-scaling-duty-factor-bone-curvature-and-limb) | bone diameter as mass^.35 over 32 mammals, 0.02 to 3 500 kg; legs straighter with size | SEARCH |
| [Hutchinson 2021, giant land animals](https://pmc.ncbi.nlm.nih.gov/articles/PMC8214834) | posture stops helping near 300 kg, after that bones must thicken: our `calm` | SEARCH |
| [Howland and others 2004, eyes](https://news.cornell.edu/node/281291) | eye length follows mass by one law per group; the power used (.19) is PRIOR | SEARCH |
| [Pennycuick 1990 and 1996](https://cob.silverchair.com/jeb/article-pdf/199/7/1613/3391219/jexbio_199_7_1613.pdf) | wing beat from mass, pull, span, area and air (already in `motion`) | SEARCH |
| Greenewalt 1962, wing loading 53 m^(1/3) N/m2 | wing area; a search did not find the number | PRIOR |
| [Nagy and others 1999](https://doi.org/10.1146/annurev.nutr.19.1.247) | energy spent outdoors as mass^.734 (mammals), .889 (reptiles); we use .75 for all | SEARCH |
| [Damuth 1981](https://www.nature.com/articles/290699a0) and [the 2011 test](https://pmc.ncbi.nlm.nih.gov/articles/PMC3130248) | a species' share of the food does not depend on its size, so numbers go as mass^-.75; real slopes are shallower | SEARCH |
| Lieth 1975, the [Miami model](https://search.r-project.org/CRAN/refmans/soilassessment/html/NPPmodel.html) | plant growth from warmth and rain; formula PRIOR | SEARCH |
| Lindeman 1942 | about a tenth passes from step to step | PRIOR |
| [Allen's rule](https://pmc.ncbi.nlm.nih.gov/articles/PMC2780940) | warm places, larger ears and other bare parts | SEARCH |
| [Boxshall 2004, arthropod limbs](https://www.cambridge.org/core/product/842C166E177C08E13F137447DBFDBF96) and [limb patterning](https://pmc.ncbi.nlm.nih.gov/articles/PMC3284331) | one kind of limb, many jobs; mostly one pair is made special and the rest stay legs: our species do that | SEARCH |
| [Murray, coat patterns](https://www.math.ttu.edu/~anpeace/files/Math5354Papers/murray_SciAm.pdf) | pattern follows size of the body; the very large go plain (PRIOR) | SEARCH |
| [Niklas and Spatz 2004](https://pmc.ncbi.nlm.nih.gov/articles/PMC524850) and [Greenhill's law](https://ocw.mit.edu/courses/3-a26-freshman-seminar-the-nature-of-engineering-fall-2005/6ee45831e800c976e79d6c359e2ed3d0_treeheight.pdf) | stems against buckling: height as width^(2/3) and pull^(-1/3) | SEARCH |
| [Kiang and others 2007](https://arxiv.org/abs/astro-ph/0701391) | leaves dark under red stars | SEARCH |
| [Duncan, on No Man's Sky](https://gamedeveloper.com/production/video-learning-to-love-procedural-art-while-making-i-no-man-s-sky-i-) | few templates, many mixes; taste put into the ranges. Its limit, that one meets the same template again, is why ours starts from a family per world | SEARCH |
| [Working creature designers](https://www.creativebloq.com/features/15-tips-for-better-creature-design) | black shape first; large, middle, small; one idea: the nine numbers of the filter | SEARCH |
| `aliens-2`, `animals-2`, `motion`, `alien-lands`, `niches`, `plant-kinds`, `other-life` | builder, records, shared laws, worlds, 36 anchors | READ |
