# Global urbanization relocates cultural diversity to the distributional tails: Evidence from nearly one million real-world social images

This repository contains Python/PyTorch implementation details of analyzing culture diversity across various global urbanization scales, a framework we term XXX.  The approach proposes a two-tier architecture integrating computer vision and cultural psychology to analyze how people take pictures in nearly one million global social media photos. Our findings suggest that culture differences are not erased but relocated. For more details, please refer to our paper [XXX]().

<img src="imgs/flowchart.png" alt="image" style="zoom: 50%;" />





---

# Dataset Preparation

We analyzed global social media images sourced from the **Yahoo Flickr Creative Commons 100 Million** ([YFCC100M](https://dl.acm.org/doi/10.1145/2812802)) dataset (2004–2014). The YFCC100M is the largest publicly and freely available multimedia collection, containing metadata for approximately 99.2 million photos and 0.8 million videos from [Flickr](https://www.flickr.com/), all of which were shared under one of the various [Creative Commons](https://creativecommons.org/) licenses.

How to obtain the images shot in the New York, Tokyo, Washtenaw, and Shiga:

- Accessing the  [metedata](https://multimediacommons.wordpress.com/yfcc100m-core-dataset/) of YFCC100M, stored as **Bzip2-compressed files** named `yfcc100m_dataset-id.bz2`;

- Since the metadata only provides the Longitude and Latitude of the image or video shooting address. Thus, to assign administrative attributes to the raw YFCC100M images, we utilized the **Spatial Join technique within the ArcGIS 10.8 environment** (Esri, Redlands, CA) to assign administrative attributes to the raw YFCC100M images. Spatial Join is a core Geographic Information Science (GIS) operation that transfers attributes between layers based on spatial relationships. Please refer to the supplementary materials for more details. Through this process, images are tagged with hierarchical administrative descriptors:

  - **Country Level**: Identified via the `NAME\_0' field;
  - **Province/Prefecture/State Level**: Identified via the `NAME\_1' field;
  - **City/County Level**: Identified via `NAME\_2' and `NAME\_3' fields for finer granularity;

- Download this repo 

  ```
  bash
  git clone https://github.com/TomatooEgg/Cultural-relocation.git
  ```

- Running the code in the `YFCC100M-imgs-download` directory to download the corresponding images for the four cities; 



---

# Facial Prominence & General Subject Prominence

While Masuda et al.'s classical lab work, which defined **face prominence** as the ratio of the size of the face to the entire frame, involved a small sample amenable to manual measurement, the massive scale of our naturally-occurring dataset necessitated an automated computational approach. Furthermore, as the initial inquiry was about object-context attentional bias, we also extend **portrait only to all subjects** by estimating **general subject prominence**. We employ two SOTA pre-trained deep learning models: 

1) **Face Detection**: using Multi-task Cascaded Convolutional Networks (MTCNN);
2) **Salient Object Detection**: using U²-Net to quantify facial content and the relative size of the most visually salient subject in an image;



## Facial prominence

We thank [face.evoLVe](https://github.com/ZhaoJ9014/face.evoLVe) for providing the base implementation. 

To compute facial prominence:

- Refer to `run.sh` in the `Face_detect` directory;
- the ratio of the size of the face to the entire frame (facial prominence ratio) is then calculated;

## General subject prominence

We thank [U-2-Net](https://github.com/xuebinqin/U-2-Net) for providing the base implementation.  

To compute general subject prominence:

- Refer to `run.sh` in the `U-2-Net` directory;
- Download `u2net_portrait.pth` from [GoogleDrive](https://drive.google.com/file/d/1IG3HdpcRiDoWNookbncQjeaPN28t90yW/view?usp=sharing) or [Baidu Disk(chgd)](https://pan.baidu.com/s/1BYT5Ts6BxwpB8_l2sAyCkw) and place it into the directory: `.U-2-Net/saved_models/u2net/`
- The relative size of the most visually salient subject is then estimated;



---

# Multimodal LLM scene classification

To isolate situational affordances in Study 3, we utilized a Multimodal Large Language Model (MLLM) for zero-shot scene classification. The model was instructed to perform three classification tasks simultaneously. Data from Task 1 (People detection) and Task 2 (Indoor/Outdoor) were excluded from the current analysis to focus specifically on the Urban/Natural landscape dimensions (Task 3). On task 3, the model returned one of four possible labels: `Urban`, `Natural`, `Mixed`, or `Uncertain`. For the analysis presented in Study 3, we used only the images unambiguously classified as `Urban` or `Natural` to ensure a clean comparison between the two distinct environmental contexts. Images labeled `Mixed` or `Uncertain` were excluded from this specific analysis:

- Download the MLLM weights from [mPLUG-Owl3-7B-241101](https://huggingface.co/mPLUG/mPLUG-Owl3-7B-241101);
- Refer to `run.sh` in the `SceneCls_LVLM` directory;





---

# Citation

## Reference

```markdown
@article{thomee_yfcc100m_2016,
	title = {{YFCC100M}: {The} {New} {Data} in {Multimedia} {Research}},
	volume = {59},
	issn = {0001-0782, 1557-7317},
	shorttitle = {{YFCC100M}},
	number = {2},
	journal = {Communications of the ACM},
	author = {Thomee, Bart and Shamma, David A. and Friedland, Gerald and Elizalde, Benjamin and Ni, Karl and Poland, Douglas and Borth, Damian and Li, Li-Jia},
	month = jan,
	year = {2016},
	note = {arXiv:1503.01817 [cs]},
	pages = {64--73},
}

@article{masuda_culture_2008,
	title = {Culture and {Aesthetic} {Preference}: {Comparing} the {Attention} to {Context} of {East} {Asians} and {Americans}},
	volume = {34},
	issn = {0146-1672, 1552-7433},
	shorttitle = {Culture and {Aesthetic} {Preference}},
	number = {9},
	journal = {Personality and Social Psychology Bulletin},
	author = {Masuda, Takahiko and Gonzalez, Richard and Kwan, Letty and Nisbett, Richard E.},
	month = sep,
	year = {2008},
	pages = {1260--1275},
}

@article{MTCNN_2016,
	title = {Joint {Face} {Detection} and {Alignment} {Using} {Multitask} {Cascaded} {Convolutional} {Networks}},
	volume = {23},
	number = {10},
	journal = {IEEE Signal Processing Letters},
	author = {Zhang, Kaipeng and Zhang, Zhanpeng and Li, Zhifeng and Qiao, Yu},
	year = {2016},
	pages = {1499--1503},
}

@article{U2-Net,
	title = {U2-{Net}: {Going} deeper with nested {U}-structure for salient object detection},
	volume = {106},
	issn = {00313203},
	shorttitle = {U2-{Net}},
	journal = {Pattern Recognition},
	author = {Qin, Xuebin and Zhang, Zichen and Huang, Chenyang and Dehghan, Masood and Zaiane, Osmar R. and Jagersand, Martin},
	month = oct,
	year = {2020},
	pages = {107404},
}
```





If you find our code useful, please consider citing:

```markdown
@article{XXX,
    author    = {Jingyi, Duan and Guanghui, Shi and Song, Tong and Siyun, Chen and Xuefeng, Liang and Kaiping, Peng},
    title     = {Global urbanization relocates cultural diversity to the distributional tails: Evidence from nearly one million real-world social images},
}.
```





