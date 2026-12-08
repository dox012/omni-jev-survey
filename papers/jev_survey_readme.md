<p align="left">
<a href="https://github.com/OmniAI-Lab-CUHKSZ"><img src="assets/cuhksz_omniai_lab.png" width="230" alt="CUHKSZ | OmniAI Lab"/></a>
</p>

<div align="center">

<h1><a href="assets/jev_survey_logo.pdf"><img src="assets/jev_survey_logo.png" width="46" align="middle" alt="Jev Survey logo"/></a> Jev-Like Models in Decision Systems:<br>A Survey and Benchmark</h1>

<p>
Yiwei Gao<sup>1*</sup>, Chenhao Zhang<sup>1*</sup>, Mingcheng Ye<sup>2*</sup>, Jiale Chen<sup>3*</sup>, Junbo Zhang<sup>1</sup>, Mingxuan Li<sup>1</sup>, Hongbin Xu<sup>4</sup>,<br>
Hehe Fan<sup>5</sup>, Baoyuan Wu<sup>1</sup>, Ming Li<sup>1†</sup>, Zheng Zhu<sup>6</sup>, Boxin Shi<sup>7</sup>, Ehsan Adeli<sup>8</sup>
</p>

<p><sub>
<sup>1</sup>The Chinese University of Hong Kong, Shenzhen &nbsp;
<sup>2</sup>Beijing Institute of Technology &nbsp;
<sup>3</sup>Shenzhen University &nbsp;
<sup>4</sup>South China University of Technology<br>
<sup>5</sup>Zhejiang University &nbsp;
<sup>6</sup>GigaAI &nbsp;
<sup>7</sup>Peking University &nbsp;
<sup>8</sup>Stanford University<br>
<sup>*</sup>Equal contribution &nbsp; <sup>†</sup>Corresponding author
</sub></p>

<p>
<a href="https://omniai-lab-cuhksz.github.io/REAL_JEV/"><img src="https://img.shields.io/badge/Project-Website-087F75?style=for-the-badge" alt="Project website"/></a>
<a href="https://www.preprints.org/manuscript/202611.2129/v1"><img src="https://img.shields.io/badge/Preprint-202611.2129-1E6BB8?style=for-the-badge" alt="Preprint 202611.2129"/></a>
<a href="Jev-Like_Models_and_Decision_Systems_A_Survey.pdf"><img src="https://img.shields.io/badge/Paper-PDF-B31B1B?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="Paper PDF"/></a>
<a href="Supplementary_Materials.pdf"><img src="https://img.shields.io/badge/Supplement-PDF-5865F2?style=for-the-badge" alt="Supplementary material PDF"/></a>
<a href="#jevlimit"><img src="https://img.shields.io/badge/JevLimit-Benchmark-0000FF?style=for-the-badge" alt="JevLimit benchmark"/></a>
<a href="docs/references.md"><img src="https://img.shields.io/badge/Survey_References-316-7C3AED?style=for-the-badge" alt="316 references in the survey"/></a>
<a href="https://github.com/OmniAI-Lab-CUHKSZ/REAL_JEV"><img src="https://img.shields.io/github/stars/OmniAI-Lab-CUHKSZ/REAL_JEV?style=for-the-badge&logo=github&color=F5B700" alt="GitHub stars"/></a>
</p>
<p>
<img src="https://img.shields.io/badge/Coverage-Through_Dec_2026-2F5FE0?style=flat-square" alt="Coverage through December 2026"/>
<img src="https://img.shields.io/badge/Last_Update-2026--12--07-0EA5E9?style=flat-square" alt="Last update 2026-12-07"/>
<a href="https://github.com/OmniAI-Lab-CUHKSZ/REAL_JEV/pulls"><img src="https://img.shields.io/badge/PRs-Welcome-4B8278?style=flat-square" alt="PRs welcome"/></a>
</p>

<p>
<a href="#overview">Overview</a> ·
<a href="https://omniai-lab-cuhksz.github.io/REAL_JEV/">Explore</a> ·
<a href="#table-of-contents">Documentation</a> ·
<a href="#jevlimit">JevLimit Benchmark</a> ·
<a href="docs/references.md">Papers &amp; Resources</a> ·
<a href="#citation">Citation</a>
</p>

</div>

<p align="center">
<a href="assets/jev_teaser.pdf"><img src="assets/jev_teaser.png" width="100%" alt="Overview of the survey: learn to judge, judge to act, and learn from execution."/></a>
</p>
<p align="center"><sub><i>Learn to judge, judge to act, and learn from execution.</i></sub></p>

<a id="overview"></a>

## 📖 Overview

**Decision models.** A decision model turns supplied evidence and a question into a typed judgment that software can use directly. The caller defines the answer space at inference time: `Choice` returns probabilities over options, `Score` a distribution over rating levels, and `Noul` the probability that a statement is true. **Jev**, developed by TypeSafe AI, and emerging **Jev-like models** bring this interface to tasks such as selecting sources, checking claims, and choosing actions.

**Our motivation.** Agents repeatedly decide what to read, which tool to call, and whether they have enough evidence to act. Reusable judgments can reduce repeated deliberation, while reasoning and retrieval can supply what a fast judgment needs. Their value depends on how the workflow constructs options, acquires evidence, coordinates computation, and on how execution feedback improves later decisions.

**This project** connects **Learn to Judge → Judge to Act → Learn from Execution** through:

- **A survey of decision models:** their evolution, architectures, training, inference, reliability, and roles in agent systems.
- **The JevLimit benchmark:** controlled tests of grounded choice and judgments at supplied agent workflow states, including how decisions respond to changing evidence and options.
- **A curated literature collection:** all **316 references** in the survey, plus related papers, models, code, and resources.

Read the [paper](Jev-Like_Models_and_Decision_Systems_A_Survey.pdf), visit the [project website](https://omniai-lab-cuhksz.github.io/REAL_JEV/), or start with the [survey guide](docs/survey.md).

<a id="table-of-contents"></a>

## 🗂️ Explore the Project

| Topic | Where to go |
| :--- | :--- |
| **Survey and research agenda** | [Typed decisions, model evolution, and future directions](docs/survey.md) |
| **Building Jev models** | [Architectures, training, inference, and model comparisons](docs/models.md) |
| **Datasets and benchmarks** | [Training resources, evaluation, and empirical findings](docs/benchmarks.md) |
| **JevLimit benchmark** | [Benchmark tracks, scope, and results](docs/benchmarks.md#jevlimit) |
| **Complete benchmark results** | [JevLimit: 60 configurations](docs/jevlimit-results.md) · [External benchmarks: 48 configurations](docs/external-benchmarks.md) · [CSV exports](docs/results/README.md) |
| **Agents and applications** | [Workflow roles, runtime coordination, and learning from execution](docs/workflows.md) |
| **Papers and resources** | [Full reference collection, organized by topic](docs/references.md) |
| **Further discussion & insights** | [High-level perspectives on decision systems on our website](https://omniai-lab-cuhksz.github.io/REAL_JEV/) |

[Browse all documentation →](docs/README.md)

For further discussion, [explore our project website](https://omniai-lab-cuhksz.github.io/REAL_JEV/). We discuss when extra reasoning helps, how decision spaces can evolve, and how execution experience can improve future judgments and workflows.

<a id="jevlimit"></a>

## <img src="assets/jevlimit_logo.png" height="24" alt="JevLimit logo"/> JevLimit Benchmark

**JevLimit is a benchmark for Jev-like decision models**, introduced with this survey. It compares Jev, other typed decision models, and general-purpose LLMs on two tracks:

| Track | What it tests | Reported scale |
| :--- | :--- | :--- |
| **Static decisions** | Grounded choice, evidence sufficiency, rule composition, and evidence changes. | 11,976 grounded-choice items; 3,000 focused items; 360 matched evidence-change triplets. |
| **Agent workflow judgments** | Six judgment types at supplied states from ALFWorld, AppWorld, and ToolSandbox, covering facts, state updates, actions, effects, and rejection or selection. | 3,613 main questions and 387 controls from 296 tasks. |

The paper reports **60 JevLimit configurations**, covering decision APIs, local decision models, and autoregressive LLM baselines. Results expose uneven performance across judgment types, with recurring difficulties in judging action effects and rejecting unacceptable candidates. The [supplement](Supplementary_Materials.pdf) adds results for **48 configurations across DecisionPivot, System1-Arena, and SO-Arena**, with 36 metrics covering capability, reliability, and latency.

[Explore JevLimit →](docs/benchmarks.md#jevlimit) · [Full results](docs/jevlimit-results.md) · [External benchmarks](docs/external-benchmarks.md) · [Supplement](Supplementary_Materials.pdf)

**Benchmark evaluation code and question data are coming soon.** [Aggregate result tables are available as CSV](docs/results/README.md).

<a id="news"></a>

## 📰 News

- **[2026/12/06]** We release the **JevLimit benchmark** with the updated [survey PDF](Jev-Like_Models_and_Decision_Systems_A_Survey.pdf) and [project website](https://omniai-lab-cuhksz.github.io/REAL_JEV/). Code and data are coming soon.
- **[2026/11/20]** Our survey is available on [Preprints.org](https://www.preprints.org/manuscript/202611.2129/v1).

<a id="citation"></a>

## 📝 Citation

If you find this survey, JevLimit, or this repository useful, please cite our paper ([Preprint](https://www.preprints.org/manuscript/202611.2129/v1) · [PDF](Jev-Like_Models_and_Decision_Systems_A_Survey.pdf)) and consider giving the repository a star.

```bibtex
@misc{jev_survey_2026,
  title        = {Jev-Like Models in Decision Systems: A Survey and Benchmark},
  author       = {Gao, Yiwei and Zhang, Chenhao and Ye, Mingcheng and
                  Chen, Jiale and Zhang, Junbo and Li, Mingxuan and
                  Xu, Hongbin and Fan, Hehe and Wu, Baoyuan and
                  Li, Ming and Zhu, Zheng and Shi, Boxin and Adeli, Ehsan},
  year         = {2026},
  howpublished = {Preprints.org, 202611.2129},
  url          = {https://www.preprints.org/manuscript/202611.2129/v1}
}
```

<a id="contributing"></a>

## 🤝 Contributing

We welcome additions and corrections. Please open an [issue](https://github.com/OmniAI-Lab-CUHKSZ/REAL_JEV/issues) or a pull request with the paper title, link, and the section where it fits in the [reference collection](docs/references.md).

<div align="center">

<a href="https://github.com/OmniAI-Lab-CUHKSZ"><b>OmniAI Lab @ CUHK-Shenzhen</b></a>

</div>
