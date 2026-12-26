#!/usr/bin/env python3
"""Merge verified Overleaf metadata discovered in 10-result listing batches.

This file records only real Overleaf listings returned by the connected account.
Batch search results overlap, so records are deduplicated by Overleaf project ID.
Titles/descriptions are not asserted to be paper contents.
"""
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from import_overleaf import record

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/projects.json'
# (id, title, UTC last-updated timestamp, source search batch)
DISCOVERED = [
('6a5c75b88a81a2abda84b169','Medical Image Colorization Techniques: Emerging Trends and Research Patterns (R3)','2026-12-19T12:21:37.683Z','medical'),
('6aa7ab7513ee215e6e20a4d2','Report (Development of an Innovative Medical Imaging Diagnostic System Based on MoE Architecture) (Copy)','2026-09-14T08:08:21.403Z','medical'),
('69d5faa1af999bf36237066e','Ataskaita (Development of an Innovative Medical Imaging Diagnostic System Based on MoE Architecture)','2026-06-24T08:56:57.053Z','medical'),
('65f5d4a792e91b03586a1cca','Explainability of Disease Classification from Medical Images using XGrad-Cam (Paper - 2)','2024-08-02T17:03:12.386Z','medical'),
('664e2a4753e3c7e5d8fd76c6','Medical-KOA (Copy)','2024-05-22T17:24:23.867Z','medical'),
('65a950a987dd0c752c92cb05','[Postdoc project]: Conference paper on fairness of methods for medical imaging based diagnostics.','2024-02-10T19:20:25.273Z','medical'),
('65a9508f65e3d8ce622df6b7','[Postdoc project]: Conference on the analysis of explainability of the medical diagnostics procedures','2024-02-10T19:18:40.792Z','medical'),
('65a950b8870d99ef7dfae2b4','[Postdoc project]: Paper on Reinforcement Learning in Medical Imaging','2024-02-10T19:15:58.289Z','medical'),
('65a94f7bc032892f18368451','[PostDoc project]: Paper on Explainability and Fairness in Medical Imaging','2024-02-10T18:51:48.632Z','medical'),
('643b91737044e07007d1e81d','Artificial Intelligence in Medical Imaging','2023-06-24T08:41:00.984Z','medical'),
('6a95b9d5d067220e8d24396c','Reliability-Aware MIMO State-Space Fusion  for Trustworthy RGB--LiDAR Forest Perception for Terrestrial Forest Robotics','2026-12-21T17:35:23.849Z','robot'),
('6ab7897ab63c8540be640e0a','Maze Escape Algorithms for Autonomous Mobile Robots: A Comprehensive Survey of Reactive, Graph-Based, Incremental, Probabilistic, and Learning Methods','2026-09-26T09:22:08.957Z','robot'),
('657d5264cced6a3b48ea0458','ForestPath: Path Planning Algorithm for Robots [Robotics and Autonomous Systems]','2024-03-16T06:51:52.708Z','robot'),
('63ebdcbf4e86c9ce1bbe936e','Collaborative Robots for Industry 5.0','2023-11-12T17:56:51.989Z','robot'),
('65239dc992eba3944df76fb8','Queer Robotics','2023-10-12T20:30:14.006Z','robot'),
('63af17959a3d1889396e02c1','Anhropomorphic industrial robot [MDPI Electronics]','2023-06-05T10:02:33.742Z','robot'),
('63d21f2a2b8b7218797c4c75','Metaverse of Robots','2023-03-26T08:18:05.776Z','robot'),
('6acb924ff33af398a99bcb04','THICKET: Topology-Aware Hidden-Branch Beliefs and Counterfactual Active Perception for Risk-Constrained UAV Navigation in Dense Forests','2026-12-22T11:51:16.859Z','forest'),
('6aaf8e7816df5ade0d5d056d',': A pH-Adaptive Thermodynamic--Regime Digital Twin for Multi-Source Forest Aluminum Cycling','2026-12-22T08:11:05.135Z','forest'),
('6ab00f39eb83287873717a72','CrHYPER-MoE Twin: A Dynamic Multi-Scale Hypergraph Mixture-of-Experts Transformer for Multi-Source Forest Chromium-Cycle Modeling','2026-12-21T18:03:05.625Z','forest'),
('6b02a708dfe4b41d94b82a7d','BioSPEC-3D: Predictability-Calibrated Biological Spectral Reconstruction of Brain MRI and PET via Noncommuting Neuroanatomical Operators','2026-11-22T09:54:12.805Z','PET'),
('6b253fb0ab920a8e225c340d','Prime-Factor Pooling of Cosine Orders for Hyperspectral Image Classification','2026-12-19T19:09:05.062Z','image'),
('67ece9ded9a03067f02f4993','Terrestrial ecosystem detection based on deep learning framework and satellite image geographical information','2026-12-19T14:41:24.146Z','image'),
('68bbd4f86b628f62b8810c5a','Sim-to-Real Differentiable Rendering for Single-Image Log-Stack Volume Estimation in Industrial Foresting','2026-11-25T09:00:01.449Z','image'),
('6aed96dea6c8a139f8b8df11','KAMPINOS: Terrestrial smartphone image data of visibly crooked tree stems in Kampinos Forest, Poland','2026-11-23T20:23:44.510Z','image'),
('6aeda1dad5d301174886708f','Forest Floor Biodiversity Benchmark Image Dataset','2026-11-06T09:47:53.417Z','image'),
('6aed9d9237a591108bad7ccd','Forest Floor Biodiversity Benchmark Image Dataset: Smartphone imagery of litter, low vegetation and deadwood from the Warsaw region, Poland','2026-11-06T09:27:46.878Z','image'),
('6ae0ad05650713e454e057a4','Forest Floor Biodiversity Benchmark Image Dataset: 5,523 Full HD smartphone images of understory vegetation, litter, moss and deadwood from the Warsaw','2026-10-27T14:28:32.932Z','image'),
('6abc066bee55b5179bbc0a16','KAOHS-21K: A smartphone image dataset of old pedunculate oak bark condition and visible tree defects in Kaunas A','2026-10-09T14:53:12.819Z','image'),
('68dea4b94c585aefd171958f','ForestResU-Net: A Hybrid Deep Learning Model for Low-Resolution Forest Segmentation using Digital Orthophotos and RGB Imagery','2025-12-20T07:27:33.079Z','image'),
('68f3361affa774995b2c8d0b','EEG--EMG Approaches and Deep Learning Techniques for Emotion Recognition and Prediction in VR (Copy)','2026-09-02T12:58:43.061Z','EEG'),
('6b25445435e391670d3757ea','UAV-Based Hyperspectral Remote Sensing of Forest Disturbances: Spectral Biomarkers, Intelligent Analytics, and Operational Readiness','2026-12-18T14:33:56.764Z','UAV'),
('6a44214d226b64f370cc48ff','Signal Processing for Adversarially Robust UAV Navigation:','2026-07-19T20:22:47.915Z','UAV/signal'),
('6a2e67784c51d0d20650c3d3','Distance-Aware Domain-Adversarial UAV Acoustic Recognition','2026-06-25T19:07:14.304Z','UAV'),
('665037f48270d878636ef740','Comment [Environmental Modelling & Software] - accepted','2024-06-13T05:37:33.784Z','software'),
('6aa2fbbd20fd9b8326eafdda','Forest Timber Stacks Dataset','2026-12-08T10:33:11.977Z','dataset'),
('6aa2f7c8c6db5435112babd4','Forest trash dataset','2026-10-10T12:37:14.455Z','dataset'),
('6aa2f1f6aa6a632a449fb529','exact dataset-centred title from Zenodo record','2026-09-10T18:07:50.331Z','dataset'),
('676a8ce0939268d01ea2e556','[Forest 35] Forest dataset analysis [itais2026]','2026-08-30T12:03:04.463Z','dataset'),
('684fee2858c3e09d9b7f6a4b','[Book] Dataset Curation','2026-06-29T10:11:13.113Z','dataset'),
('695622d4a8d2e36fe5b93147','Indonesia pulp dataset paper','2026-06-15T03:32:10.427Z','dataset'),

('6b15194ad56ae13ef9dfeafa','PruneGraph: Counterfactual Branch Topology Learning for Autonomous Tree Pruning from Partial 3D Observations','2026-12-21T16:21:59.449Z','graph'),
('6b1524a129f1a4a312d1a6aa','GridGuard: Uncertainty-Aware Tree Branch Graph Learning for Vegetation Clearance Assessment along Electrical Transmission Corridors','2026-12-17T12:48:21.346Z','graph'),
('6b151b05d56ae13ef9e0a58e','PhyloBranch: Hierarchical Branching Graph Transformers for Sensor-Invariant Forest Tree Species Recognition','2026-12-17T06:36:29.035Z','graph'),
('6a327ed62191f22d7610b2e0','Parameter-Efficient Foundation Model Adaptation for Detecting and Grading Ips typographus Infestation','2026-12-16T19:36:31.456Z','graph'),
('6b1519644e11bd4b7950bba6','ChronoGraph: Developmentally Constrained Topological Graph Learning for Non-Destructive Forest Tree Age Estimation from LiDAR Point Clouds','2026-12-16T06:45:37.661Z','graph'),
('6b15197a52bcc89789d9958d','WindGraph: Physics-Informed Topological Graph Learning for Mechanical Vulnerability Assessment of Forest Trees from Incomplete LiDAR Point Clouds','2026-12-12T16:00:56.772Z','graph'),
('6b1519944e11bd4b7950d787','TopoCarbon: Uncertainty-Aware Branch Topology Learning for Non-Destructive Forest Biomass Estimation','2026-12-20T19:10:45.194Z','learning'),
('6b15201bf4373863eea47b84','TopoPrint: Learning Persistent Architectural Fingerprints for Cross-Temporal and Cross-Sensor Forest Tree Re-Identification','2026-12-16T10:56:32.745Z','learning'),
('6a38d1a617b13acfe43c58a9','MetaAnt: Cross-Species Meta-Learning for Ant Traffic Counting and Plant Stress Assessment','2026-12-16T08:16:03.893Z','learning'),
('68ffceddb9c52475b7690013','Understanding of Derivatives through a Virtual Interactive Learning Environment','2026-10-15T14:13:11.385Z','learning'),
('67ecfc62e06a59e6bb26d5b7','[Asia-4] A Context-Aware Spatio-Temporal Fusion Deep Learning Framework for Urban Parking Monitoring','2026-10-06T18:15:00.196Z','learning'),
('6713fa9c3c07e8f5c489ff74','Modeling Green Production Adoption in Circular Wood Product Supply Chains Using Evolutionary Game Theory','2026-12-21T12:53:59.517Z','model'),
('6b056ddf15efc97c38b10e2e','kampinos triangulation (paper 1) [LoRa Propagation Modelling]','2026-12-01T05:45:38.977Z','model'),
('6ac50e93a28e261381d61607','Forest Resilience Modelling: From Ecological Mechanisms to Multiscale Prediction, Uncertainty-Aware Digital Twins, and Adaptive Management','2026-11-12T09:18:18.108Z','model'),
('65ff57bac3fe9cbe8b164d9e','Quantum Stochastic Multi‑Objective Model for a Circular Green Supply Chain Network Design [in progress]','2026-10-06T17:56:44.238Z','model'),
('6713efeb8cdf4557beb7afc4','Coordination Mechanisms in Sustainable Timber Supply Chains [Journal of Modelling in Management]','2026-10-01T13:06:42.030Z','model'),
('6abb6633657d7454b3fbb098','[ICSCM2027] XyloMORPH: Mass-Conserving Material-Lineage Hypergraph Neural Operators for Timber Supply-Chain Modelling','2026-09-30T07:37:14.642Z','model'),
('67d5a9a0faf2d027d1a1f475','[ITC 26] Robust E-Commerce Recommendation Using Diffusion Networks with Two-Tower BERT-LSTM Models','2026-09-28T17:03:06.000Z','model'),
('6ab75179c97af2773709ba0e','ZnPRISM: A Cross-Compartment Joint-Embedding Predictive World Model for Forest Zinc Cycling','2026-09-26T05:01:22.172Z','model'),
('6ae07d3b3c5d09ffaa126582','AI_Society_Critical_Review_Explainability_Full_LaTeX_Package','2026-10-27T10:53:09.288Z','review'),
('6a58d8509dd2b8ffbba78edc','Marketing review paper','2026-09-18T14:48:04.150Z','review'),
('69844dc11d420d1c17549b7d','Review of PV Methods [Plonis-1]','2026-08-28T08:21:51.114Z','review'),
('6a43c141c61cbba44cacb14b','RSER solar resilience review','2026-07-17T05:29:56.226Z','review'),
('6a43bc1ea796b2d2bd5270b8','Renewable and Sustainable Energy Reviews','2026-07-16T06:39:06.992Z','review'),
('6a4412d9e8122d234bbb0b14','Computer Science Review','2026-07-15T11:48:11.338Z','review'),
('6936d01f646218ba66cbe24f','Sarwar Glicemia Review_Article (Copy su RD)','2025-12-29T08:48:24.100Z','review'),
('6735aaf1c0cecb79f89ee68b','[ITC 08] Multimodal Hierarchical Deep Learning Model for Tourism Review Analysis and Sentiment Classification','2025-05-30T06:16:02.096Z','review'),
('64328fd9adfdb9b5af164fb2','Artificial Intelligence in Cancer - Review','2024-08-02T07:22:17.761Z','review'),
('6a9316c29c5f584768be3482','Complex Networks 2026 - HiForest-AGO [Paper 156]','2026-11-25T19:23:56.210Z','network'),
('6aed964537a591108ba5fc46','PLGA-Net: A Pareto-Elastic Loop-Carried Graph Attention Network for Fine-Grained Bark-Defect Recognition','2026-11-13T05:48:24.366Z','network'),
('68ea1f893d4f61d04e9bea59','Hierarchical Mesh Networking of Forest IoT Sensor Nodes for Scalable Environmental Sensing [Journal of Communication Systems]','2026-10-08T05:36:50.311Z','network'),
('6a931692b8e36eb1e25d2bbc','Complex Networks 2026 - ForestBFF [Paper 146]','2026-10-07T18:57:01.763Z','network'),
('67ed35ee1d761a794d0e5307','[Asia-3] HySAS-Net: A Hybrid Semantic-Aesthetic Segmentation Network for Intelligent Packaging Design','2026-09-27T15:43:36.799Z','network'),
('6ab78bd856b3ab720d5b85e5','FeONSAGER: A Thermodynamic Variational Deep Network for Redox--Mineral Transformation and Forest Iron Cycling','2026-09-26T09:13:26.423Z','network'),

('6a9318efc3f0c914aaece821','WHISPERS 2026 Phyto-MIMO [Paper 95]','2026-10-07T10:00:18.659Z','2026'),
('6a9318b25a80ff99be7f80e9','WHISPERS 2026 - PhytoScan [Paper 94]','2026-10-07T09:52:02.116Z','2026'),
('6aa91f45b68b8d1ce373152c','PassageField_STAG2026_LaTeX','2026-09-18T14:45:28.570Z','2026'),
('6aa4db56376c6146a420bdcb','egPublStyle_STAG2026','2026-09-18T14:24:18.543Z','2026'),
('6aa56dba31e88f2ef3917278','ForestFlow_ICDLT_2026_paper_2','2026-09-18T13:38:13.927Z','2026'),
('6a930d2f408dd5457879394d','ISCMI 2026 - PhasorForest-M3 (Paper 2)','2026-09-11T13:58:27.207Z','2026'),
('6aa03cc25116074a3349c3eb','FabricFlowGuard_ICDLT_2026_paper_1','2026-09-11T10:29:49.025Z','2026'),
('6a930cfdb0621b54ee6a36ab','ISCMI 2026 - SylvaGhost (Paper 1)','2026-09-10T07:21:49.347Z','2026'),
('688c83004a172b407c311866','Efficient Channel Residual and Spatial-Channel Hybrid Attention Mechanism Fusion Model for Hyperspectral Image Classification','2025-08-06T18:53:06.057Z','classification'),
('67d5a885561bc922dd3dba24','[ITC 22] Big Data Classification','2025-05-30T07:19:29.902Z','classification'),
('67960454e78035aca24f2ae2','Vision Transformer for Classification of Wheat Leaf Diseases','2025-01-31T07:57:42.721Z','classification'),
('6706629c91958c4fa5218017','Densely Convolutional BU-NET Framework for Breast Multi-organ Cancer Nuclei Segmentation through Histopathological Slides and Classification using (2)','2024-10-09T11:18:39.524Z','classification'),
('66e975d4807dff5bcefec94e','Densely Convolutional BU-NET Framework for Breast Multi-organ Cancer Nuclei Segmentation through Histopathological Slides and Classification using (1)','2024-09-17T12:28:45.864Z','classification'),
('65f5d4937bf8bc1854a72064','Interpreting CNN for Brain Tumor Classification using XGrad-Cam (Paper - 1)','2024-08-02T17:34:11.669Z','classification'),
('66ace196847b25287dd7106d','Densely Convolutional BU-NET Framework for Breast Multi-organ Cancer Nuclei Segmentation through Histopathological Slides and Classification using Opt','2024-08-02T14:29:50.841Z','classification'),

]

def main():
    existing=json.loads(DATA.read_text(encoding='utf-8'))
    by_id={x['id']:x for x in existing}
    for id,title,updated,batch in DISCOVERED:
        r=record(title, f'https://www.overleaf.com/project/{id}', updated, rid=id, source='Overleaf connected search: '+batch)
        if id not in by_id: by_id[id]=r
    projects=sorted(by_id.values(),key=lambda x:(x.get('updated',''),x['title']), reverse=True)
    DATA.write_text(json.dumps(projects,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Wiki now contains {len(projects)} unique verified Overleaf records; +{len(projects)-len(existing)} added.')

if __name__=='__main__':main()
