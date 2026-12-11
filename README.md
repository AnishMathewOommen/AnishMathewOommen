<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d1117,50:1f6feb,100:00b4d8&height=170&section=header&text=Anish%20Mathew%20Oommen&fontColor=ffffff&fontSize=42&fontAlignY=35&desc=Robotics%20Software%20Engineer%20II%20%7C%20Perception%20for%20Autonomous%20Vehicles&descAlignY=57&descSize=16" width="100%" alt="banner" />

<a href="https://github.com/AnishMathewOommen">
<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=20&pause=1200&color=58A6FF&center=true&vCenter=true&width=720&lines=Camera+%2B+LiDAR+perception+for+off-road+autonomy;ROS+1+Noetic+%E2%86%92+ROS+2+Humble%2C+shipped+on+NVIDIA+Jetson;Upstream+contributor+to+Ultralytics+YOLO" alt="what I do" />
</a>

<br/>

<img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Fsearch%2Fissues%3Fq%3Drepo%253Aultralytics%252Fultralytics%2520author%253AAnishMathewOommen%2520type%253Apr%2520is%253Amerged&query=%24.total_count&label=PRs%20merged%20into%20Ultralytics&style=for-the-badge&color=0b5394&logo=github&logoColor=white" alt="merged PRs" />
<img src="https://img.shields.io/badge/Boson%20Motors-Autonomy%20Team-1f6feb?style=for-the-badge" alt="employer" />
<img src="https://img.shields.io/badge/Chennai,%20India-UTC%2B5%3A30-151b23?style=for-the-badge" alt="location" />
<img src="https://komarev.com/ghpvc/?username=AnishMathewOommen&style=for-the-badge&color=1f6feb&label=PROFILE+VIEWS" alt="views" />

</div>

---

I build the **camera- and LiDAR-based perception** that lets autonomous trucks and construction machines operate off-road — the segmentation models, the sensor-fusion filters, and the safety-critical ROS nodes that decide when the vehicle brakes. Everything I ship runs on **NVIDIA Jetson inside Docker, in the field, on real hardware**.

```yaml
role:      Robotics Software Engineer II @ Boson Motors India   # intern Aug 2022 → full-time Aug 2023
owns:      camera + LiDAR perception model development, obstacle detection, safety nodes
runtime:   ROS 1 Noetic & ROS 2 Humble · NVIDIA Jetson/Tegra · Docker · ZED2i stereo + LiDAR
currently: upstreaming fixes to Ultralytics YOLO · LIO-SAM mapping · learning AI agents & VLMs
```

## 🛠 What I actually work on

| Domain | What I build | Representative work |
| :-- | :-- | :-- |
| **Perception models** | Instance & semantic segmentation tuned for unstructured off-road scenes | Prompt-free YOLOE instance segmentation and YOLO26 semantic segmentation nodes on ZED2i; label-locked tracking (BoTSORT + majority-vote identity) to kill flicker |
| **Sensor fusion** | LiDAR × camera filtering that decides what is really an obstacle | C++ ROS node resolving every projected point through a `std::bitset<256>` lookup table — O(1) per pixel — with a three-tier removable / protected / unknown policy and a majority-vote 3D rescue pass |
| **Safety-critical nodes** | The logic between "I see something" and "brake" | Obstacle-stop-planner tuning, time-based stop-confirmation filtering to suppress false brakes, nighttime insect false-positive elimination in LiDAR clustering (height + density + volume gates) |
| **Reliability on the edge** | Nodes that survive a bad camera, a bad frame, and a long shift | Camera fault monitor detecting black / white / uniform frames, engaging brakes, publishing diagnostics and auto-recovering the container via the Docker socket |
| **ROS 2 migration** | Moving the stack forward without losing throughput | Ported the semantic-segmentation pipeline to Humble with GPU-resident mask ops (`torch.isin`, GPU palette lookup) and a Foxglove marker bridge for live debugging |
| **Mapping** | Localisation and map building | LIO-SAM |

<div align="center">
<img src="https://skillicons.dev/icons?i=python,cpp,pytorch,opencv,docker,linux,git,github,githubactions,grafana,postgres,sqlite,anaconda,bash&theme=dark&perline=14" alt="stack" />
<br/>
<sub><b>Also:</b> ROS 1 / ROS 2 · Ultralytics YOLO · NumPy · Pandas · scikit-learn · Foxglove · InfluxDB · Jetson JetPack · Power BI</sub>
</div>

## 🌍 Open source

<!-- OSS:START -->
**12 merged upstream pull requests** across 3 projects - [luxonis/depthai-ros](https://github.com/luxonis/depthai-ros), [nightrome/spindle-lidar](https://github.com/nightrome/spindle-lidar), [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics).

| Merged | Project | Contribution |
| :-- | :-- | :-- |
| `2026-12-10` | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) | [Return the model from the custom get_model() examples in the trainer docs](<https://github.com/ultralytics/ultralytics/pull/27656>) |
| `2026-12-10` | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) | [Fix Adam/AdamW CUDA training crash on torch 2.0-2.4 with grayscale data, distillation or compile=True](<https://github.com/ultralytics/ultralytics/pull/27652>) |
| `2026-12-10` | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) | [Fix benchmark() on Python 3.8 and raise the polars floor to 0.20.4](<https://github.com/ultralytics/ultralytics/pull/27650>) |
| `2026-12-10` | [nightrome/spindle-lidar](https://github.com/nightrome/spindle-lidar) | [Fix spindle fit rejecting times stored as float seconds or milliseconds](<https://github.com/nightrome/spindle-lidar/pull/2>) |
| `2026-12-09` | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) | [Load weights from folders with an apostrophe instead of failing or loading a different file](<https://github.com/ultralytics/ultralytics/pull/27631>) |
| `2026-12-09` | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) | [Fix the ddp_cleanup docstring example raising AttributeError: source_data](<https://github.com/ultralytics/ultralytics/pull/27629>) |

<sub>Auto-generated from the GitHub API &middot; last refreshed 11 Dec 2026 UTC</sub>
<!-- OSS:END -->

> Most of these are the unglamorous kind: silent wrong-answer bugs, old-Python and old-CUDA breakage, export paths that fail on one version boundary. They come straight out of running YOLO on constrained edge hardware every day.

## 📦 Selected repositories

<div align="center">

<a href="https://github.com/AnishMathewOommen/AI-Driven-Customer-Churn">
<img src="https://github-stats-extended.vercel.app/api/pin/?username=AnishMathewOommen&repo=AI-Driven-Customer-Churn&theme=github_dark&hide_border=true" width="49%" alt="churn" />
</a>
<a href="https://github.com/AnishMathewOommen/Intelligent_smoking_behavior_analyzer">
<img src="https://github-stats-extended.vercel.app/api/pin/?username=AnishMathewOommen&repo=Intelligent_smoking_behavior_analyzer&theme=github_dark&hide_border=true" width="49%" alt="smoking behaviour analyzer" />
</a>
<a href="https://github.com/AnishMathewOommen/Intelligent_credit_score_classifier">
<img src="https://github-stats-extended.vercel.app/api/pin/?username=AnishMathewOommen&repo=Intelligent_credit_score_classifier&theme=github_dark&hide_border=true" width="49%" alt="credit score classifier" />
</a>
<a href="https://github.com/AnishMathewOommen/Netflix-Movie-Recommender">
<img src="https://github-stats-extended.vercel.app/api/pin/?username=AnishMathewOommen&repo=Netflix-Movie-Recommender&theme=github_dark&hide_border=true" width="49%" alt="movie recommender" />
</a>

</div>

## 📊 By the numbers

<div align="center">

<img src="https://github-stats-extended.vercel.app/api?username=AnishMathewOommen&show_icons=true&include_all_commits=true&theme=github_dark&hide_border=true&rank_icon=github&card_width=450" height="170" alt="stats" />
<img src="https://streak-stats.demolab.com?user=AnishMathewOommen&theme=github-dark-blue&hide_border=true&date_format=j%20M%5B%20Y%5D" height="170" alt="streak" />

<img src="https://github-contributor-stats.vercel.app/api?username=AnishMathewOommen&limit=5&theme=github_dark&hide_border=true&combine_all_yearly_contributions=true" height="180" alt="top contributed repos" />
<img src="https://github-stats-extended.vercel.app/api/top-langs/?username=AnishMathewOommen&layout=compact&theme=github_dark&hide_border=true&langs_count=8" height="180" alt="languages" />

<img src="https://github-profile-summary-cards.vercel.app/api/cards/repos-per-language?username=AnishMathewOommen&theme=github_dark" height="190" alt="repos per language" />
<img src="https://github-profile-summary-cards.vercel.app/api/cards/productive-time?username=AnishMathewOommen&theme=github_dark&utcOffset=5.5" height="190" alt="productive time" />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/AnishMathewOommen/AnishMathewOommen/output/snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/AnishMathewOommen/AnishMathewOommen/output/snake-light.svg" />
  <img src="https://raw.githubusercontent.com/AnishMathewOommen/AnishMathewOommen/output/snake-dark.svg" width="100%" alt="contribution snake" />
</picture>

</div>

## 🤝 Get in touch

Happy to talk about off-road perception, squeezing vision models onto Jetson, or anything ROS. Open to collaborating on applied computer-vision and autonomy projects.

<div align="center">

[![Email](https://img.shields.io/badge/mathewanish2002@gmail.com-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:mathewanish2002@gmail.com)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/anish-mathew-oommen/)
[![LeetCode](https://img.shields.io/badge/LeetCode-FFA116?style=for-the-badge&logo=leetcode&logoColor=black)](https://leetcode.com/u/codeswithanish/)
[![GeeksforGeeks](https://img.shields.io/badge/GeeksforGeeks-2F8D46?style=for-the-badge&logo=geeksforgeeks&logoColor=white)](https://www.geeksforgeeks.org/user/anishmathewoommen/)

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:00b4d8,50:1f6feb,100:0d1117&height=100&section=footer" width="100%" alt="footer" />

</div>
