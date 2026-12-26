import type { RecommendationItem } from '../types';

export const mockRecommendations: RecommendationItem[] = [
  {
    id: 'rec-001',
    stackCode: 'MERN_FULL_STACK',
    title: 'Modern Full-Stack Cloud Native',
    category: 'Full-Stack Web & Cloud',
    summary:
      'Full-stack web application development specializing in scalable React frontends, TypeScript safety, and Node.js REST services.',
    matchScore: 94,
    difficulty: 'Intermediate',
    estimatedTimeToLearn: '8-10 Weeks',
    targetRoles: [
      'Full-Stack Developer',
      'Frontend Engineer',
      'Web Applications Specialist',
      'Software Development Engineer',
    ],
    technologies: [
      {
        name: 'React.js',
        category: 'Frontend',
        description: 'Component-based reactive UI library with hooks and context state',
      },
      {
        name: 'TypeScript',
        category: 'Frontend',
        description: 'Static type safety aligned with backend API schemas',
      },
      {
        name: 'Tailwind CSS',
        category: 'Frontend',
        description: 'Utility-first responsive design system and layout engine',
      },
      {
        name: 'Node.js & Express',
        category: 'Backend',
        description: 'Asynchronous JavaScript API gateway and REST middleware',
      },
      {
        name: 'MongoDB',
        category: 'Database',
        description: 'Document-oriented NoSQL database for flexible JSON records',
      },
      {
        name: 'Docker & AWS Basics',
        category: 'DevOps',
        description: 'Containerized builds and cloud deployment pipelines',
      },
    ],
    whyRecommendedSnippet:
      'Highest compatibility: 95% Web Dev Lab score, declared Cloud interest, and solid JavaScript foundation.',
    rank: 1,
    roadmap: [
      {
        phase: 'Phase 1: Architecture & UI Engineering',
        duration: 'Weeks 1-3',
        title: 'Modern TypeScript + React 19 Ecosystem',
        topics: [
          'Custom Hooks & Context State',
          'Tailwind Utility Architecture',
          'Client Performance & Vite Bundling',
        ],
        recommendedResource: 'SKIT Web Dev Lab Manual & FullStackOpen Part 1-5',
      },
      {
        phase: 'Phase 2: RESTful Microservices & Persistence',
        duration: 'Weeks 4-6',
        title: 'Node.js Express + MongoDB Atlas Integration',
        topics: [
          'JWT Authentication & Middleware',
          'Mongoose Schema Design & Indexing',
          'Microservice API Gateway Patterns',
        ],
        recommendedResource: 'Official Node.js Docs & MongoDB University M220JS',
      },
      {
        phase: 'Phase 3: Cloud Native Deployment & DevOps',
        duration: 'Weeks 7-9',
        title: 'Containerization with Docker & Cloud Hosting',
        topics: [
          'Multi-Stage Dockerfiles',
          'GitHub Actions CI/CD Pipeline',
          'AWS EC2 / Vercel Production Deployments',
        ],
        recommendedResource: 'Docker Deep Dive & AWS Academy Cloud Foundations',
      },
    ],
  },
  {
    id: 'rec-002',
    stackCode: 'IOT_EMBEDDED_SYSTEMS',
    title: 'IoT Cloud Gateway & Smart Systems',
    category: 'Internet of Things & Edge Systems',
    summary:
      'Hardware-software connected systems integrating ESP32 microcontrollers, MQTT sensor telemetry, and cloud monitoring dashboards.',
    matchScore: 88,
    difficulty: 'Intermediate',
    estimatedTimeToLearn: '10-12 Weeks',
    targetRoles: [
      'IoT Systems Engineer',
      'Embedded Solutions Developer',
      'Smart Infrastructure Specialist',
      'Firmware Engineer',
    ],
    technologies: [
      {
        name: 'ESP32 / MQTT',
        category: 'IoT',
        description: 'Low-power Wi-Fi/BLE microcontroller and lightweight telemetry protocol',
      },
      {
        name: 'C / C++ & Python',
        category: 'Backend',
        description: 'Embedded firmware logic and edge gateway processing scripts',
      },
      {
        name: 'Node-RED',
        category: 'IoT',
        description: 'Flow-based visual wiring for hardware events and cloud APIs',
      },
      {
        name: 'InfluxDB',
        category: 'Database',
        description: 'High-throughput time-series database for continuous sensor streams',
      },
      {
        name: 'React Dashboard',
        category: 'Frontend',
        description: 'Real-time WebSocket telemetry charts and device alert console',
      },
    ],
    whyRecommendedSnippet:
      'Leverages your CSE-IoT branch coursework, 92% Microprocessor & Sensors lab score, and real-time dashboard interest.',
    rank: 2,
    roadmap: [
      {
        phase: 'Phase 1: Sensor Interfacing & Protocols',
        duration: 'Weeks 1-4',
        title: 'Microcontroller Programming & MQTT Brokers',
        topics: [
          'ESP32 / Arduino C++ Fundamentals',
          'MQTT Publish/Subscribe Topologies (Mosquitto)',
          'Sensor Calibration (DHT22, Ultrasonic, I2C/SPI)',
        ],
        recommendedResource: 'SKIT IoT Lab Syllabus (Sem 5-6)',
      },
      {
        phase: 'Phase 2: Stream Ingestion & Time-Series DB',
        duration: 'Weeks 5-8',
        title: 'InfluxDB + Node-RED Telemetry Pipeline',
        topics: [
          'Telegraf Metrics Ingestion Agents',
          'Flux Query Language & Downsampling',
          'Edge-to-Cloud Telemetry Streaming',
        ],
        recommendedResource: 'InfluxData IoT Architecture Guides',
      },
      {
        phase: 'Phase 3: Telemetry Visualization Web Client',
        duration: 'Weeks 9-11',
        title: 'WebSocket Live Dashboards & Alerts',
        topics: [
          'Real-Time Canvas Telemetry Visualizers',
          'Device Anomaly Alert Thresholds',
          'Hardware-in-the-Loop Capstone Project',
        ],
        recommendedResource: 'React + WebSockets IoT Showcase Tutorials',
      },
    ],
  },
  {
    id: 'rec-003',
    stackCode: 'AI_ML_ENGINEERING',
    title: 'Applied AI & Intelligent Web Services',
    category: 'AI / ML & API Engineering',
    summary:
      'End-to-end intelligent applications combining scikit-learn predictive models, TreeSHAP explainability, and FastAPI microservices.',
    matchScore: 81,
    difficulty: 'Advanced',
    estimatedTimeToLearn: '12-14 Weeks',
    targetRoles: [
      'AI Application Developer',
      'Machine Learning Engineer',
      'MLOps Associate',
      'Backend AI Engineer',
    ],
    technologies: [
      {
        name: 'Python (FastAPI)',
        category: 'Backend',
        description: 'High-performance asynchronous Python API framework with Pydantic validation',
      },
      {
        name: 'scikit-learn & SHAP',
        category: 'AI_ML',
        description: 'Supervised ensemble models and transparent feature attribution',
      },
      {
        name: 'Pandas & NumPy',
        category: 'AI_ML',
        description: 'Vectorized feature preprocessing and dataset normalization',
      },
      {
        name: 'React.js Client',
        category: 'Frontend',
        description: 'Interactive model explainability dashboards and inference UI',
      },
      {
        name: 'PostgreSQL',
        category: 'Database',
        description: 'Relational persistence for predictions, metrics, and vector embeddings',
      },
    ],
    whyRecommendedSnippet:
      'Builds on your strong analytical academic standing (82% DAA, 84% DBMS) and expands your Python skills toward deployable AI services.',
    rank: 3,
    roadmap: [
      {
        phase: 'Phase 1: Supervised ML & Feature Engineering',
        duration: 'Weeks 1-4',
        title: 'Random Forest & TreeSHAP Mathematics',
        topics: [
          'Data Imputation & MinMax Scaling',
          'Stratified K-Fold Cross-Validation',
          'Feature Importance & Model Evaluation Metrics',
        ],
        recommendedResource: 'scikit-learn user guide & Hands-On Machine Learning (Géron)',
      },
      {
        phase: 'Phase 2: High-Performance Model Serving',
        duration: 'Weeks 5-8',
        title: 'FastAPI Asynchronous Microservice Architecture',
        topics: [
          'Pydantic Data Contracts & Schemas',
          'Joblib Model Serialization & In-Memory Singletons',
          'Sub-50ms Inference Endpoints & CORS Gateways',
        ],
        recommendedResource: 'FastAPI in Production by Sebastián Ramírez',
      },
      {
        phase: 'Phase 3: Full-Stack XAI Integration',
        duration: 'Weeks 9-12',
        title: 'Explainable AI Consumer Client',
        topics: [
          'Visualizing TreeSHAP in React',
          'Feedback Loops & Drift Detection',
          'Docker Container Deployment',
        ],
        recommendedResource: 'Explainable Machine Learning in Practice (Springer)',
      },
    ],
  },
  {
    id: 'rec-004',
    stackCode: 'CLOUD_DEVOPS',
    title: 'Cloud Native Infrastructure & DevOps',
    category: 'Cloud Infrastructure & SRE',
    summary:
      'Modern cloud infrastructure automation, scalable containerized workloads, and automated CI/CD release pipelines.',
    matchScore: 76,
    difficulty: 'Intermediate',
    estimatedTimeToLearn: '10-12 Weeks',
    targetRoles: [
      'Cloud Engineer',
      'DevOps Engineer',
      'Site Reliability Engineer (SRE)',
      'Platform Engineer',
    ],
    technologies: [
      {
        name: 'Docker',
        category: 'DevOps',
        description: 'Application containerization with reproducible multi-stage builds',
      },
      {
        name: 'Kubernetes',
        category: 'DevOps',
        description: 'Automated container orchestration, scaling, and service discovery',
      },
      {
        name: 'Linux & Bash',
        category: 'DevOps',
        description: 'Systems administration, process tooling, and shell automation',
      },
      {
        name: 'AWS Core Services',
        category: 'DevOps',
        description: 'Elastic compute (EC2), S3 object storage, RDS, and IAM policies',
      },
      {
        name: 'GitHub Actions',
        category: 'DevOps',
        description: 'Automated CI/CD test, lint, and deployment workflows',
      },
    ],
    whyRecommendedSnippet:
      'Strong Operating Systems score (88%) and Git workflow familiarity provide a solid base for cloud automation.',
    rank: 4,
    roadmap: [
      {
        phase: 'Phase 1: Linux Internals & Containerization',
        duration: 'Weeks 1-4',
        title: 'Docker Container Architecture & Shell Automation',
        topics: [
          'Multi-Stage Dockerfile Optimization',
          'Linux Kernel Namespaces & cgroups',
          'Container Networking & Storage Volumes',
        ],
        recommendedResource: 'The Linux Command Line & Docker Deep Dive',
      },
      {
        phase: 'Phase 2: Container Orchestration & IaC',
        duration: 'Weeks 5-8',
        title: 'Kubernetes Clusters & Infrastructure as Code',
        topics: [
          'Pods, Deployments, Services & Ingress',
          'Helm Package Management',
          'Terraform AWS Resource Provisioning',
        ],
        recommendedResource: 'Kubernetes Up & Running & HashiCorp Learn',
      },
      {
        phase: 'Phase 3: Automated CI/CD & Observability',
        duration: 'Weeks 9-12',
        title: 'GitHub Actions, Prometheus & Grafana Monitoring',
        topics: [
          'Automated Test & Release Pipelines',
          'Prometheus Metrics Exporters & Scrape Configs',
          'Grafana Dashboards & SRE Alerting Rules',
        ],
        recommendedResource: 'Google Site Reliability Engineering (SRE) Handbook',
      },
    ],
  },
  {
    id: 'rec-005',
    stackCode: 'DATA_ANALYTICS',
    title: 'Data Engineering & Business Analytics',
    category: 'Data Science & BI',
    summary:
      'Enterprise data processing, automated ETL workflows, relational warehousing, and executive intelligence dashboards.',
    matchScore: 73,
    difficulty: 'Intermediate',
    estimatedTimeToLearn: '8-10 Weeks',
    targetRoles: [
      'Data Analyst',
      'Data Engineer',
      'Business Intelligence Specialist',
      'Database Developer',
    ],
    technologies: [
      {
        name: 'PostgreSQL & Advanced SQL',
        category: 'Database',
        description: 'Complex analytical querying, CTEs, window functions, and warehousing',
      },
      {
        name: 'Python & Pandas',
        category: 'AI_ML',
        description: 'Automated data wrangling, cleaning, and statistical aggregation',
      },
      {
        name: 'Apache Spark / DuckDB',
        category: 'AI_ML',
        description: 'High-throughput columnar and distributed analytics engines',
      },
      {
        name: 'PowerBI / Tableau',
        category: 'Frontend',
        description: 'Interactive KPI reporting and visual data storytelling',
      },
    ],
    whyRecommendedSnippet:
      'Supported by your 84% DBMS theory grade and relational modeling background; pairs well with introductory Python.',
    rank: 5,
    roadmap: [
      {
        phase: 'Phase 1: Advanced SQL & Relational Warehousing',
        duration: 'Weeks 1-3',
        title: 'Complex Analytical Querying & Schemas',
        topics: [
          'Window Functions, CTEs & Recursive Queries',
          'Star & Snowflake Schema Data Modeling',
          'Query Execution Plans & B-Tree Index Optimization',
        ],
        recommendedResource: 'Mode Analytics SQL Tutorial & PostgreSQL Documentation',
      },
      {
        phase: 'Phase 2: Python Data Engineering & ETL',
        duration: 'Weeks 4-7',
        title: 'Automated ETL Pipelines with Pandas & DuckDB',
        topics: [
          'Data Cleaning & Anomaly Imputation',
          'High-Performance Columnar Queries with DuckDB',
          'Scheduled Automated Batch Ingestion',
        ],
        recommendedResource: 'Python for Data Analysis by Wes McKinney',
      },
      {
        phase: 'Phase 3: BI Dashboards & Storytelling',
        duration: 'Weeks 8-10',
        title: 'PowerBI / Tableau Executive KPI Dashboards',
        topics: [
          'DAX Analytical Formulas & Calculations',
          'Interactive Visual Drill-downs & Slicers',
          'Data Storytelling & Executive Summaries',
        ],
        recommendedResource: 'Microsoft PowerBI PL-300 Certification Material',
      },
    ],
  },
  {
    id: 'rec-006',
    stackCode: 'MOBILE_APP_DEV',
    title: 'Cross-Platform Mobile Engineering',
    category: 'Mobile App Engineering',
    summary:
      'Native-performing Android and iOS mobile applications built with reactive UI widgets, offline caching, and cloud sync.',
    matchScore: 68,
    difficulty: 'Intermediate',
    estimatedTimeToLearn: '8-10 Weeks',
    targetRoles: [
      'Mobile App Developer',
      'Flutter Engineer',
      'Cross-Platform Specialist',
      'App UI/UX Developer',
    ],
    technologies: [
      {
        name: 'Flutter & Dart',
        category: 'Frontend',
        description: 'Single-codebase reactive UI toolkit compiled to native ARM code',
      },
      {
        name: 'Firebase',
        category: 'Backend',
        description: 'Managed authentication, Firestore real-time sync, and push notifications',
      },
      {
        name: 'REST & GraphQL APIs',
        category: 'Backend',
        description: 'Typed client-server integration for mobile data workflows',
      },
      {
        name: 'SQLite / Drift',
        category: 'Database',
        description: 'Offline-first local persistence on mobile devices',
      },
    ],
    whyRecommendedSnippet:
      'Your strong React UI component experience transfers smoothly to Flutter declarative widget architectures.',
    rank: 6,
    roadmap: [
      {
        phase: 'Phase 1: Flutter & Dart Foundations',
        duration: 'Weeks 1-3',
        title: 'Reactive Mobile UI Design & Layouts',
        topics: [
          'Dart Object-Oriented Semantics',
          'Stateless vs. Stateful Widget Tree',
          'Responsive Mobile Layouts & Material Design 3',
        ],
        recommendedResource: 'Official Flutter Apprentice & Dart Language Tour',
      },
      {
        phase: 'Phase 2: State Management & Offline Persistence',
        duration: 'Weeks 4-7',
        title: 'Riverpod Architecture & SQLite',
        topics: [
          'Predictable State Flow Patterns',
          'Local Storage with SQLite/Drift',
          'REST API Integration & Offline Synchronization',
        ],
        recommendedResource: 'Flutter Engineering Tutorials by Andrea Bizzotto',
      },
      {
        phase: 'Phase 3: Firebase Integration & App Release',
        duration: 'Weeks 8-10',
        title: 'Cloud Backend & Store Deployment Pipelines',
        topics: [
          'Firebase Authentication & Cloud Firestore',
          'Push Notifications (FCM)',
          'Play Store & TestFlight Release Packaging',
        ],
        recommendedResource: 'Google Developers Mobile Certification Guide',
      },
    ],
  },
  {
    id: 'rec-007',
    stackCode: 'CYBERSECURITY',
    title: 'Security Engineering & Network Defense',
    category: 'Cybersecurity & Infrastructure',
    summary:
      'Defensive security architecture, network traffic vulnerability assessment, cryptography, and automated auditing.',
    matchScore: 62,
    difficulty: 'Advanced',
    estimatedTimeToLearn: '12-14 Weeks',
    targetRoles: [
      'Security Analyst',
      'Cybersecurity Engineer',
      'Network Defense Specialist',
      'SOC Analyst',
    ],
    technologies: [
      {
        name: 'Linux Security & Scripting',
        category: 'DevOps',
        description: 'OS hardening, firewall rules, and shell security auditing',
      },
      {
        name: 'Python Security Tools',
        category: 'Backend',
        description: 'Automated network scanning and vulnerability assessment scripts',
      },
      {
        name: 'Wireshark & Tcpdump',
        category: 'DevOps',
        description: 'Deep packet inspection and network protocol forensics',
      },
      {
        name: 'Cryptography & OpenSSL',
        category: 'Backend',
        description: 'TLS certificate chains, symmetric/asymmetric encryption, and auth tokens',
      },
    ],
    whyRecommendedSnippet:
      'Aligns with Computer Networks & Operating Systems coursework (88% OS), requiring deeper Linux and network security practice.',
    rank: 7,
    roadmap: [
      {
        phase: 'Phase 1: Network Protocols & Packet Inspection',
        duration: 'Weeks 1-4',
        title: 'Packet Analysis & Firewall Hardening',
        topics: [
          'TCP/IP Handshake & Protocol Dissection',
          'Wireshark Capture Filters & Traffic Baselines',
          'Linux iptables, UFW & Host Hardening',
        ],
        recommendedResource: 'CompTIA Security+ Study Guide & Wireshark Analyst',
      },
      {
        phase: 'Phase 2: Security Automation & Cryptography',
        duration: 'Weeks 5-8',
        title: 'Python Security Scripting & Encryption',
        topics: [
          'Automated Vulnerability Scanning with Nmap/Python',
          'Symmetric (AES) & Asymmetric (RSA/ECC) Cryptography',
          'TLS Certificate Chains & Public Key Infrastructure (PKI)',
        ],
        recommendedResource: 'Violent Python & Serious Cryptography',
      },
      {
        phase: 'Phase 3: SOC Operations & Incident Response',
        duration: 'Weeks 9-12',
        title: 'Blue Team Defenses & Threat Detection',
        topics: [
          'SIEM Log Analysis (Elasticsearch / Splunk)',
          'MITRE ATT&CK Framework Mapping',
          'Incident Response Runbooks & Post-Mortems',
        ],
        recommendedResource: 'SANS Blue Team Handbook & OWASP Top 10 Guides',
      },
    ],
  },
];
