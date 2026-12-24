# Robust blind image watermarking: sources for the design

## 0. How to read this, and its limits

**Access was poor, and it limits this review.** The network settings of this session blocked arXiv, publisher sites, university sites and blogs. Only GitHub and package registries could be opened directly. Papers were therefore seen through a search tool that returns quoted extracts of the paper's page. I did not read any of the academic papers in full. Check a number at its link before it decides anything costly.

| Label | Meaning here |
|---|---|
| **READ** | I opened the file or page myself (source code, data, official documentation). |
| **ABSTRACT** | The number or claim is in the paper's own abstract, as quoted by the search tool. |
| **EXTRACT** | A fragment of the source's own body text, as quoted by the search tool. Surrounding conditions not seen. |
| **SECONDHAND** | Someone else reports it. |
| **PRIOR** | My memory only. Not checked. |
| **CALC** | My own arithmetic; inputs are stated. |

EXTRACT and CALC are additions to the four labels requested, because calling those numbers READ or ABSTRACT would be false. Statements headed "Use" are my judgement, not the source's.

## 1. Embedding rules

**1. Cox, Kilian, Leighton, Shamoon (1997).** Secure spread spectrum watermarking for multimedia. IEEE Trans. Image Processing 6(12):1673–1687. [IEEE](https://ieeexplore.ieee.org/document/650120)
- A Gaussian vector goes into the perceptually most significant spectral components. Robustness to geometry assumes the original is available for registration (ABSTRACT), so it is not blind.
- Figures show JPEG at 10% and 5% quality (EXTRACT). A length of 1000 and strength 0.1 are PRIOR.
- **Use:** put the mark where the picture has energy. Leave the need for the original.

**2. Chen, Wornell (2001).** Quantization index modulation. IEEE Trans. Information Theory 47(4):1423–1443. [MIT copy](https://dsp-group.mit.edu/wp-content/uploads/2024/11/QuantizationIndexMod.pdf)
- QIM is "provably better" than additive spread spectrum against square-error-bounded attacks; it adds dither modulation and distortion compensation (ABSTRACT).
- **Use:** as a later option for the bit lines. The weakness is amplitude change (source 3), and services do change brightness, scale and sharpness.

**3. Malvar, Florêncio (2003).** Improved spread spectrum. IEEE Trans. Signal Processing 51(4):898–905. [Microsoft copy](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/MalvarFlorencioTSPApr03.pdf)
- The embedder knows the host, so it can cancel host interference. Error probability improves by "several orders of magnitude" over plain spread spectrum in typical cases. Gains resemble QIM, without its amplitude-scale sensitivity (ABSTRACT).
- **Use: yes, first choice.** For each data line, measure the host's projection and subtract part of it before adding the bit. The decoder does not change.

**4. Barni, Bartolini, Piva (2001).** Improved wavelet-based watermarking through pixel-wise masking. IEEE Trans. Image Processing 10(5):783–791. [DOI](https://dl.acm.org/doi/abs/10.1109/83.918570)
- Strength is set per pixel from texture and luminance of all subbands (ABSTRACT). No numbers seen.
- **Use:** the pixel-wise strength map. Leave the wavelet carrier: it does not give the clean scale and angle peaks we need.

**5. Podilchuk, Zeng (1998).** Image-adaptive watermarking using visual models. IEEE JSAC 16(4):525–539. [Record](https://www.semanticscholar.org/paper/Image-adaptive-watermarking-using-visual-models-Podilchuk-Zeng/d96cbef51218da572c5e1c48cf5fef6cfe939944)
- Visual models from compression give image-dependent upper bounds on insertion, in DCT and wavelet frames (ABSTRACT).
- **Use:** treat the visibility model as a hard ceiling, not a gain.

**6. Furon, Bas (2008).** Broken Arrows. EURASIP J. Information Security, 597040. [Springer](https://link.springer.com/article/10.1155/2008/597040)
- A zero-bit wavelet mark with proportional embedding, tested on 2000 pictures at PSNR 43 dB (ABSTRACT).
- A later paper says it lacks robustness to rotation and cropping (SECONDHAND, [arXiv 2011.07355](https://arxiv.org/pdf/2011.07355)).
- **Use:** proof of what classical marks reach once geometry is solved separately.

**7. invisible-watermark (ShieldMnt).** [GitHub](https://github.com/ShieldMnt/invisible-watermark)
- DWT-DCT on one chroma plane, 64 bits at 1920x1080. Its table: JPEG, noise and brightness pass; 50% resize, rotation and crop fail. Decoding is not guaranteed even without attack, and flat backgrounds do badly (READ).
- **Use:** as the naive baseline to beat.

## 2. Geometry: templates, tiles, features

**8. Ó Ruanaidh, Pun (1998).** Rotation, scale and translation invariant spread spectrum digital image watermarking. Signal Processing 66(3):303–317. [Record](https://www.researchgate.net/publication/350087153_Rotation_scale_and_translation_invariant_spread_spectrum_digital_image_watermarking)
- Fourier–Mellin invariants, blind extraction (ABSTRACT). One example carries 104 bits (EXTRACT).
- **Use:** log-polar search for scale and angle. Leave embedding in the invariant domain, which costs quality.

**9. Pereira, Pun (2000).** Robust template matching for affine resistant image watermarks. IEEE Trans. Image Processing 9(6):1123–1129. [Geneva archive](https://archive-ouverte.unige.ch/unige:47477)
- A template in the Fourier domain, recovered through polar maps after a general affine change (ABSTRACT). About 14 template points is PRIOR.
- **Use: yes.** This is the direct ancestor of our pilots.

**10. Lin, Wu, Bloom, Cox, Miller, Lui (2001).** Rotation, scale, and translation resilient watermarking for images. IEEE Trans. Image Processing 10(5):767–782. [IEEE](https://ieeexplore.ieee.org/document/918569/)
- Log-polar Fourier magnitudes, summed along log-radius: rotation becomes a cyclic shift, translation has no effect. Tested on 2000 images, with some cropping resistance (ABSTRACT).
- **Use:** the cheap one-dimensional angle search as a first pass. Leave the payload side: summing discards capacity.

**11. Kutter (1998).** Watermarking resisting to translation, rotation, and scaling. Proc. SPIE 3528:423–431. Original not opened; described in [Lu et al.](https://homepage.iis.sinica.edu.tw/file/entry/9964/FULLTEXT/zh/tr05002.pdf)
- Shifted copies of one mark give nine autocorrelation peaks. The outer peaks are weaker, and autocorrelation does not recover the crop offset (SECONDHAND).
- **Use:** repetition as a second detector. Pilot phases supply the missing offset.

**12. Voloshynovskiy, Deguillaume, Pun (2001).** Multibit digital watermarking robust against local nonlinear geometrical distortions. Proc. ICIP. [IEEE](http://ieeexplore.ieee.org/document/958294/)
- Models random bending as a set of local affine changes, with the mark repeated in small blocks and a penalised maximum-likelihood fit. "High robustness" on StirMark (ABSTRACT).
- **Use: yes.** Estimate one global affine first, then a smooth field of small local corrections from pilot phases.

**13. Deguillaume, Voloshynovskiy, Pun (2002).** Estimation and recovering from general affine transforms. Proc. SPIE 4675. [Geneva copy](https://cvml.unige.ch/publications/postscript/2002/DeguillaumeVoloshynovskiyPun_SPIE2002.pdf)
- An affine change keeps a peak lattice a lattice, so fit the whole lattice, with a Hough or Radon approximation that tolerates noise and missing points (ABSTRACT).
- **Use:** score the lattice jointly. Never trust single peaks.

**14. Grid-shaped pilot signals (APSIPA Trans., 2025).** Estimation of geometric transformation matrices using grid-shaped pilot signals. [arXiv 2601.18385](https://arxiv.org/abs/2601.18385)
- Horizontal and vertical grid lines have different values, so the Radon transform gives angles and spacing and also settles orientation. Simulated scaling, rotation, shear and cropping show "low error" (ABSTRACT); values not seen.
- **Use:** make the pilot set asymmetric, so 90°, 180° and mirror ambiguities vanish.

**15. Digimarc patents**, for example [US 6975744](https://patents.google.com/patent/US6975744B2/en) and [US 2004/0218782](https://patentimages.storage.googleapis.com/d3/76/0f/ada4a14c85b6e7/US20040218782A1.pdf).
- Impulses in the Fourier magnitude with pseudorandom phase, found by matched filtering in log-polar space, from a 128x128 FFT (EXTRACT).
- **Use:** confirms that the template is industrial practice. Legal status was not checked.

**16. Bas, Chassery, Macq (2002).** Geometrically invariant watermarking using feature points. IEEE Trans. Image Processing 11(9). [DOI](https://doi.org/10.1109/tip.2002.801587)
- Salient points form a Delaunay tessellation, and each triangle carries the mark (ABSTRACT).

**17. Tang, Hang (2003).** A feature-based robust digital image watermarking scheme. IEEE Trans. Signal Processing. [Author copy](https://mcube.lab.nycu.edu.tw/~hmhang/publications/Jour/CWTang03.pdf)
- Mexican-hat feature points plus image normalisation (ABSTRACT).
- **Use of 16 and 17:** none. Black space, haze and snow offer few stable points, while star fields offer thousands that change with sharpening.

## 3. Attacks, printing and screens

**18. Petitcolas, Anderson, Kuhn (1998).** Attacks on copyright marking systems. LNCS 1525:218–238. [Author copy](https://www.petitcolas.net/fabien/publications/ih98-attacks.pdf)
- StirMark imitates resampling with slight bending. Removing lines or columns is very effective against simple spatial spread spectrum. Tools that fail are called "unacceptably easy to break" (EXTRACT).
- **Use:** include small random bending and line removal in the test bench.

**19. WAVES (2024).** Benchmarking the robustness of image watermarks. [GitHub](https://github.com/umd-huang-lab/WAVES)
- 26+ attacks, including diffusion regeneration and adversarial ones (READ, README).
- **Use:** its habit of plotting detection against quality loss. Regeneration attacks lie outside our threat model.

**20. Solanki, Madhow, Manjunath and others (2006).** Print and scan resilient data hiding in images. IEEE Trans. Information Forensics and Security 1:464–478. [Record](https://www.ccdc.ucsb.edu/publications/14065)
- "Several hundred" bits with perfect recovery after print and scan (ABSTRACT). A companion paper gives this range for 512x512 pictures (SECONDHAND).
- **Use:** shows that a classical method can carry close to our smallest payload through paper.

**21. Fang, Zhang, Zhou, Cui, Yu (2019).** Screen-shooting resilient watermarking. IEEE Trans. Information Forensics and Security 14(6):1403–1418. [Record](https://www.semanticscholar.org/paper/Screen-Shooting-Resilient-Watermarking-Fang-Zhang/db2a8e37a456438fbf1e8f4897e29ce4d2e30424)
- "High robustness" to screen photographs (ABSTRACT). Uses intensity-based SIFT and DCT coefficients; later work finds the keypoints unstable (SECONDHAND). Payload and PSNR not found.
- **Use:** repeated regions, and luminance rather than chroma for this path. Leave SIFT.

## 4. Seeing

**22. Watson (1993).** DCT quantization matrices visually optimized for individual images. Proc. SPIE 1913. [UC Davis copy](https://www.math.ucdavis.edu/~saito/data/quantization/watson-spie93-dctq.pdf)
- Threshold per DCT term, adjusted for local mean luminance and contrast masking; DC is excluded from masking (EXTRACT). Exponents 0.649 and 0.7 are PRIOR.
- **Use:** the structure, applied to our lines instead of DCT terms.

**23. Barten (1999, 2003)**, as implemented in [colour-science](https://github.com/colour-science/colour/blob/develop/colour/contrast/barten1999.py).
- I read part of this code and ran it (READ, CALC). Results are in section 10.
- **Use:** as the strict bound for a large, steady pattern.

**24. Ashraf, Mantiuk and others (2024).** castleCSF. Journal of Vision 24(4):5. [Data and code](https://github.com/gfxdisp/castleCSF)
- Joins 18 data sets (EXTRACT). I used its table, chiefly the 2020 "High Dynamic Range CSF" measurements ([DOI](https://doi.org/10.1167/jov.20.4.23)), for section 10 (READ).
- **Use: yes.** Measured luminance and yellow-violet thresholds in one unit are exactly what the strength map needs.

**25. Mullen (1985).** Contrast sensitivity of human colour vision to red-green and blue-yellow gratings. J. Physiology 359:381–400. [PubMed](https://pubmed.ncbi.nlm.nih.gov/3999044/)
- Colour acuity ends near 11–12 cycles per degree. No loss at low frequencies, even below 0.1. Colour is the more sensitive channel below 0.5 cycles per degree and brightness above it (ABSTRACT).
- **Use:** blue-yellow lines above 0.5, preferably above 2, cycles per degree. Never as broad blotches.

**26. Legge, Foley (1980).** Contrast masking in human vision. JOSA 70:1458–1471. [Optica](https://opg.optica.org/josa/abstract.cfm?uri=josa-70-12-1458)
- Forced-choice thresholds for 2.0 cycles per degree gratings under masking gratings (ABSTRACT). Exponents near 0.6 at high masker contrast come from another quoted source (SECONDHAND).
- **Use:** raise strength with local contrast to the power 0.6, only for texture of similar frequency and direction.

**27. Chou, Li (1995).** Perceptually tuned subband image coder based on just-noticeable distortion. IEEE Trans. CSVT 5(6):467–476. [Record](https://pascal-francis.inist.fr/vibad/index.php?action=getRecordDetail&lang=en&idt=2958310)
- Common form: 17(1−√(Y/127))+3 grey levels for Y up to 127 (SECONDHAND, [MDPI](https://www.mdpi.com/2313-433X/5/5/50)).
- Meta's [jnd.py](https://github.com/facebookresearch/watermark-anything/blob/main/watermark_anything/modules/jnd.py) adds the bright branch, 3(Y−127)/128+3, but **omits the +3 in the dark branch**. It halves red and green against blue (READ).
- **Use:** relative shape in mid tones only. **Do not use its dark values**; see section 10.

## 5. Codes

**28. Arıkan (2009).** Channel polarization. IEEE Trans. Information Theory 55(7). [arXiv 0807.3917](https://arxiv.org/html/0807.3917v5)
- Encoding and decoding in O(N log N) (ABSTRACT).

**29. Tal, Vardy (2015).** List decoding of polar codes. IEEE Trans. Information Theory. [arXiv 1206.0050](https://arxiv.org/abs/1206.0050)
- Close to maximum-likelihood decoding at moderate list size. With the right codeword picked from the list, for which a simple CRC serves, results are comparable to the LDPC codes of the time (ABSTRACT).
- **Use: yes.** Our CRC does two jobs: it selects the path and rejects false detections. Budget for this, since a larger list raises the false-accept rate.

**30. Coşkun and others (2019).** Efficient error-correcting codes in the short blocklength regime. [arXiv 1812.08562](https://arxiv.org/pdf/1812.08562)
- At (128,64), polar with a 16-bit CRC and list 32 is only "marginally better" than binary LDPC and turbo codes (EXTRACT).
- **Use:** polar is a sound choice, not a decisive one. Good soft values and correct geometry matter more.

**31. Watermarking for social networks images with improved robustness through polar codes (IEEE, 2024).** [IEEE](https://ieeexplore.ieee.org/document/10640090/)
- 5G polar codes on a template mark with a neural extractor; it derives the highest safe code rate per network, for Facebook, Messenger, VK, Telegram, Snapchat, Pinterest and WhatsApp (ABSTRACT). List size 8 (EXTRACT). Rates not seen.
- **Use:** the closest precedent for our code. Fetch the full text first.

**32. RaptorQ, RFC 6330.** [RFC](https://www.rfc-editor.org/info/rfc6330/)
- Failure probabilities 0.01, 0.0001 and 0.000001 with 0, 1 and 2 extra symbols (SECONDHAND, a patent).
- **Use:** none. Fountain codes repair erased packets; our tiles are all weak rather than some lost. Adding soft values across tiles keeps more information.

## 6. Learned marks

**33. HiDDeN (Zhu and others, 2018).** [arXiv 1807.09937](https://arxiv.org/abs/1807.09937)
- 30 bits in 128x128 (SECONDHAND, a later survey). An [independent rebuild](https://github.com/ando-khachatryan/HiDDeN) reports bit errors of 0.0096 for simulated JPEG and 0.2109 for mixed noise, and says it could not fully reproduce the paper (READ).

**34. StegaStamp (Tancik and others, 2020).** [arXiv 1904.05343](https://arxiv.org/abs/1904.05343), [code](https://github.com/tancik/StegaStamp)
- 100 raw bits, 56 after BCH (READ). About 95% of bits recovered after print or screen and camera (EXTRACT).

**35. TrustMark (Bui and others, Adobe).** [arXiv 2311.18297](https://arxiv.org/abs/2311.18297), [documentation](https://github.com/adobe/trustmark/blob/main/python/CONFIG.md)
- 100 raw bits; 40, 61, 68 or 75 protected. Typical PSNR 43–45 dB (variant Q) and 48–50 dB (P). Bit accuracy above 96% under severe noise, by its authors' account. A 256x256 residual is stretched over the whole picture, and crops up to about 20% of area are survived (READ).
- It warns that PSNR rises by about 10 dB if the mark is squeezed into the centre, while visibility gets worse (READ).
- **Use:** the best neural fallback, and the warning about PSNR.

**36. Stable Signature (Fernandez and others, 2023).** [arXiv 2303.15435](https://arxiv.org/abs/2303.15435)
- Marks a generator's decoder. On a crop keeping 10% of content, 90+% accuracy at a false-positive rate below 1e-6 (ABSTRACT).
- **Use:** none; we have no latent decoder.

**37. Watermark Anything (Sander and others, 2025).** [arXiv 2411.07231](https://arxiv.org/abs/2411.07231)
- Separate 32-bit messages, less than 1 bit wrong, from regions of at most 10% of the surface (ABSTRACT).

**38. Video Seal, Pixel Seal, Chunky Seal (Meta, 2024–2025).** [GitHub](https://github.com/facebookresearch/videoseal)
- 256 bits, and 1024 bits for Chunky Seal; strength follows a visibility map (READ). The capacity paper ([arXiv 2510.12812](https://arxiv.org/abs/2510.12812)) argues that theoretical limits are orders of magnitude higher (ABSTRACT).

**39. SynthID-Image (Gowal and others, 2025).** [arXiv 2510.09263](https://arxiv.org/abs/2510.09263)
- Deployed on Google's generated pictures (ABSTRACT). Payload and PSNR not found.

**40. Gesny, Giboulot (2026).** Do modern post-hoc watermarking methods beat Broken-Arrows? [arXiv 2605.27135](https://arxiv.org/abs/2605.27135)
- In a zero-bit test the classical mark clearly beats TrustMark and Video Seal; nearly 15 dB separates the points of full attack success (ABSTRACT, EXTRACT).
- **Use:** the best evidence that our classical path is reasonable. It is not a test of 1000-bit payloads or geometry.

**41. Gesny, Giboulot (2026).** Optimizing and securing the modern watermarking channel for images. [arXiv 2609.34744](https://arxiv.org/abs/2609.34744)
- Models neural marks as parallel Gaussian channels with two-level signals; without a secret key they are insecure (ABSTRACT).
- **Use:** the same channel model for our soft values. Derive the line layout from a key.

## 7. Implementations and services

**42. phasmcore (Phasm).** [GitHub](https://github.com/cgaffga/phasmcore), GPL-3.0
- Classical, no network: a keyed, repeated tile with pilots, convolutional code, and QIM on 8x8 block means. It claims **about 560 bytes at 1600 px**, surviving JPEG near quality 62, rescaling 0.4–2.6x, rotation within ±10° of any quarter turn, and arbitrary crops. The picture is reduced to 1600 px and saved at quality 65 first. Smooth areas can show a faint block pattern (READ; the vendor's claims, no independent test found).
- **Use:** the most relevant existing system. Benchmark against it. Do not copy code unless GPL suits us.

**43. HTML Standard, canvas.** [WHATWG source](https://github.com/whatwg/html)
- 2D canvases must use premultiplied alpha, and conversion is "a lossy operation" for colours that are not fully opaque (READ).
- With round-to-nearest, a trip through alpha 254 changes exactly 1 of 256 levels, by 1 step (CALC; other rounding rules may differ). So **a 254/255 alpha mark barely harms colour**.
- **Use:** read and write PNG bytes in our own code, never through a canvas.

**44. Service source code (READ, December 2026):** [Telegram Android](https://github.com/DrKLO/Telegram), [Telegram Desktop](https://github.com/telegramdesktop/tdesktop), [Signal Android](https://github.com/signalapp/Signal-Android), [Mastodon](https://github.com/mastodon/mastodon), [Bluesky](https://github.com/bluesky-social/social-app). Values are in table 1. This shows what the app sends; servers may process again.

**45. TrueFake (Dell'Anna, Montibeller, Boato, 2025).** [arXiv 2504.20658](https://arxiv.org/pdf/2504.20658)
- 180,000 pictures actually shared. Facebook: quality 61–92, PSNR 36.21 dB after sharing. Telegram: 85, 37.09 dB. X: 87 (EXTRACT).

**46. Giudice and others (2017).** A classification engine for image ballistics of social data. [arXiv 1610.06347](https://arxiv.org/pdf/1610.06347)
- Most networks delete camera metadata. Facebook, Twitter, Telegram, WhatsApp and Instagram always recompress; WhatsApp's threshold is 1600 px (EXTRACT).

**47. Image manipulation specifications on social networking services (2019).** [arXiv 1810.02062](https://arxiv.org/html/1810.02062v1)
- Facebook recompresses every JPEG at about 71–85 and turns 4:4:4 into 4:2:0 (EXTRACT).

**48. Practical analyses of how common platforms handle uploaded images (2023).** [arXiv 2302.12133](https://arxiv.org/pdf/2302.12133)
- Facebook resizes above 2048 px on either side. Flickr keeps JPEG files unrecompressed at full size (EXTRACT).

## 8. Final table 1: what services do to pictures

"–" means not established. Our picture is 3024x1890.

| Service | Max long side (px) | Format, quality | Metadata kept? | Alpha kept? | Source, year | Label |
|---|---|---|---|---|---|---|
| WhatsApp standard | 1600 | JPEG, estimates 50–60, ~62 and 60–75; one iPhone send read as 85 | No | No (JPEG) | [Phasm](https://phasm.app/blog/how-15-platforms-process-your-photos), phasmcore, [AccioPix](https://acciopix.com/blog/stop-whatsapp-compression-wedding-photos), [Blinkimg](https://blinkimg.com/send-high-quality-photos-on-whatsapp), 2026 | EXTRACT; "~62" READ as a vendor claim |
| WhatsApp HD | 2560–5120 by sender | JPEG 67–92 | No | No (JPEG) | AccioPix, 1 photo, 2026 | EXTRACT |
| WhatsApp as document | unchanged | unchanged | Yes | Yes | AccioPix, 2026 | EXTRACT |
| Instagram | **width** 1080 | JPEG; 70–90 for platforms in general | No | No if JPEG | [Instagram help](https://help.instagram.com/1631821640426723/); [2021 survey](https://www.researchgate.net/publication/351300465_Media_forensics_on_social_media_platforms_a_survey); a [consumer guide](https://fast.io/resources/social-media-photo-metadata-platforms-strip/) for metadata | EXTRACT; metadata SECONDHAND |
| Facebook | 2048 | JPEG 61–92, 4:2:0 | Mostly no | No if JPEG | Sources 45, 47, 48; 2019–2025 | EXTRACT |
| X, stored copy | 4096 | JPEG kept on web since 2019; 87 measured via API in 2025 | No | Small or palette PNG only | [TechCrunch](https://techcrunch.com/2019/12/11/twitter-will-now-preserve-jpeg-quality-for-photo-uploads-on-web), [X forum](https://devcommunity.x.com/t/upcoming-changes-to-png-image-support/118695), 2019; source 45 | SECONDHAND; 87 EXTRACT |
| X, timeline copy | 1200 (reported for X) | file 81.5% smaller | No | – | source 45, 2025; [1-photo test](https://imagecompressor.tools/guides), 2026 | EXTRACT |
| Telegram, normal | 1280 | JPEG; app setting 80 (Android), 87 (Desktop); 85 measured | Not when re-encoded (inferred) | No | Source 44, 2026; source 45, 2025 | READ; 85 EXTRACT |
| Telegram, high quality | 2560 | JPEG; app setting 99 (Android), 87 (Desktop) | as above | No | Source 44, 2026 | READ |
| Signal | 1600, 2048 or 4096 by level | setting 70 or 75; cap 1, 1.5 or 3 MB | – | – | Source 44, 2026 | READ |
| Discord, original | unchanged | PNG byte-identical; JPEG 0.3% smaller. Phasm instead says JPEG 80 | Disputed | Yes if byte-identical | [1-photo test](https://imagecompressor.tools/guides/does-discord-compress-images); Phasm, 2026 | EXTRACT, in conflict |
| Reddit | upload keeps size; feed copy 1080 wide | JPEG about 80–85 claimed; WebP uploads to JPEG 75 | No (claimed) | – | [Bellevue](https://www.getbellevue.com/blog/does-reddit-compress-images/), Phasm | EXTRACT, weak |
| Bluesky | 4000, 2 MB | JPEG from the app, best quality that fits; WebP seen on return | – | No | Source 44; [1-photo test](https://imagecompressor.tools/guides/does-bluesky-compress-images), 2026 | READ; WebP EXTRACT |
| Mastodon | 8.29 megapixels | quality 90 | No, except colour profile | Likely for PNG (inferred) | Source 44, 2026 | READ |
| Flickr | unchanged | JPEG not recompressed | – | – | Source 48, 2023 | EXTRACT |

A cross-check: a separate one-photo test found that Facebook kept 25.8% of a 4032x3024 picture's pixels (EXTRACT). That is exactly 2048x1536 (CALC), so the 2048 limit still held in 2026.

**Consequences.** Alpha and metadata survive only byte-preserving routes. They are useful for exact files and worthless as the main path. I found no controlled measurement of alpha per service.

### Parameter sets for the test bench

These are my choices, informed by the table. Quality uses the libjpeg scale.

| Set | Steps, in order | Result for our picture |
|---|---|---|
| **Harsh** (Instagram or WhatsApp standard, forwarded) | strip alpha and metadata; crop to 4:5 at a random offset; resize to 1080 wide; light sharpen (radius 0.6, 30%); JPEG 60, 4:2:0; decode; JPEG 70, 4:2:0 | crop 1512x1890, final 1080x1350 |
| **Typical** (Telegram, Facebook) | strip alpha and metadata; resize to 1280 **and** separately 2048 long side; JPEG 75 at 1280 and 80 at 2048, 4:2:0 | 1280x800; 2048x1280 |
| **Mild** (Mastodon, Telegram high quality) | strip metadata; flatten alpha; resize to 2560 **and** separately no resize; JPEG 90, 4:2:0; also WebP 90 | 2560x1600; 3024x1890 |

Add a stress case: full picture to 1080x675, JPEG 60. That scale, 0.357, leaves only 0.73 megapixels, or about 608 pixels per payload bit at 150 bytes and 1519 at 60 bytes (CALC). Run each set with bilinear and Lanczos resizing.

## 9. Final part 2: learned against classical, for 480–1200 bits

| Method | Bits | Need for 60–150 bytes | Fit |
|---|---|---|---|
| TrustMark | 61 protected (default) | 8–20 separate marks (CALC) | Poor; good for a 61-bit identifier |
| StegaStamp | 56 protected | 9–22 marks (CALC) | Poor; strong for cameras |
| Watermark Anything | 32 per region | 15–38 regions, before any code (CALC) | Poor |
| Video Seal | 256 raw | 2–5 marks, before any code (CALC) | Middling |
| Chunky Seal | 1024 raw | 1–2, before any code (CALC) | Closest neural option; called a larger model |
| Phasm Fortress | claims ~4480 | 1 | Proof of concept, vendor's word only |
| Our tile | 480–1200 plus CRC | 1, repeated | Best match, unproven |

Most neural payloads were set for provenance identifiers of 32–100 bits. Splitting one large picture into many small neural marks loses crop tolerance, since every part must survive. A classical tile uses the whole picture, needs no model file, runs in plain TypeScript, and has a key. Source 40 suggests that the raw signal strength of classical marks is not inferior.

**Recommendation: do not use neural marks for the payload.** The one worthwhile addition would be a 61-bit TrustMark identifier pointing to a stored record. It needs a database, about 17 MB of encoder and 45 MB of decoder (READ), and it breaks the no-neural rule. Revisit it only if camera photographs of screens become a hard requirement.

A cheaper gain is **two nested payloads**: a heavily protected core of roughly 12–16 bytes (seed plus coarse camera), and the full 60–150 bytes at a higher rate. A harsh service may then lose the detail but not the scene.

## 10. Final part 3: luminance and blue-yellow thresholds for strength

All values are amplitudes (half of peak to trough) of a steady sine wave **on a flat area, without masking**. Measured values are from the 2020 study in the castleCSF table (READ), for patches of 0.79 square degrees. Conversions to 8-bit sRGB steps are CALC, assuming 100 cd/m² white plus 0.5 cd/m² of stray light.

At **mid grey** (about 20 cd/m²), the luminance threshold is 1.18% contrast at 2 cycles per degree and 1.36% at 4. One grey step has an amplitude of 1.65%, so the threshold is about **0.7–0.8 steps**. For yellow-violet the thresholds are 5.1% and 3.9% cone contrast, or about **4.5–6 blue steps**, if red and green are adjusted to hold luminance constant. Larger areas are stricter: at 3.14 square degrees and 2 cycles per degree I get 0.5 grey steps and 4.9 blue steps. Barten's formula for a 20-degree field is far stricter still, about 0.1 grey steps at 2–4 cycles per degree, 0.2 at 8 and 0.55 at 16. Truth for a full-screen tile lies between them.

In **near black** (2 cd/m², about level 33), the measured luminance threshold is 2.7% at 1 cycle per degree, and 3.4% at 2 for a smaller patch. But one step there is already about 3.9%. So even there the limit is about **0.7–0.9 steps**, not the 14–18 that the Chou–Li formula gives. That formula would make a periodic pattern plainly visible in black space on a good screen in a dark room. With 5 cd/m² of stray light, Barten's dark limits become two to four times looser.

**Starting settings (my judgement):**

- *Total* luminance pattern in flat areas: 0.35–0.5 steps RMS, dithered before rounding. In black space use at most 0.5, and keep it off exact zero, where negative halves are clipped.
- Blue-yellow in flat areas: 2–3 blue steps, luminance-neutral.
- In texture, raise both with local contrast to the power 0.6, up to about 3–4 grey steps. Fade the gain near edges, so that it does not spill into adjoining sky.
- Limit any single line to a fraction of the total. An isolated line is seen as stripes.

**What JPEG leaves (CALC, standard tables).** A grid-aligned sine of amplitude A gives a DCT coefficient of up to 5.66A. The low-frequency luminance divisors are about 8–10 at quality 60, 5–6 at 75 and 3–4 at 85. In a perfectly flat area, a lone line survives rounding only above about 0.8, 0.5 and 0.3 steps respectively. The chroma divisors at quality 75 are 9–12, which needs about 0.9 steps of Cb, or 1.8 blue steps. That is well below the blue threshold above, whereas for luminance the two limits nearly meet. **In smooth skies blue-yellow therefore has the larger safety margin**, while luminance should carry the textured areas. Grain and noise already in the render soften the dead zone and help both.

**Line placement (CALC).** Shrinking to 1080 wide multiplies periods by 0.357. To stay in the lowest DCT terms (output periods of 8–16 px), luminance lines need source periods of about **22–45 px**. For chroma, 4:2:0 halves the resolution, so prefer the upper half of that range or longer. Lines shorter than about 11 px serve only mild services. This is the strongest conflict in the design: the lines that survive are also those the eye sees best. More tiles and soft combining, rather than more amplitude, should pay for it.

## 11. Open points

- No academic paper was read in full. Fetch 3, 9, 12, 31, 40 and 45 first.
- PNG and alpha handling per service needs our own upload test. So do WhatsApp, Instagram and Reddit quality, where sources conflict.
- PSNR hides visibility in smooth pictures. Judge strength by eye on black space and sky, on a dark-room display.
