import type { StackExplanation } from '../types';
import { mockRecommendations } from './recommendation';

export const mockExplanation: StackExplanation = {
  recommendationId: 'rec-001',
  recommendationTitle: 'Modern Full-Stack Cloud Native',
  baseConfidence: 0.52,
  summaryText:
    'The Random Forest recommendation model evaluated your verified ERP transcript, self-reported skills, and project interests. Your high marks in Web Technologies (95%) and DBMS (84%) provided the highest positive SHAP weights, while missing containerization experience represents the primary bridgeable gap.',
  topPositiveFactors: [
    {
      featureName: 'academic_course_web_tech',
      displayName: 'Grade A+ in Web Development Lab (ERP: 95/100)',
      shapValue: 0.22,
      impactDirection: 'POSITIVE',
      category: 'ERP_ACADEMICS',
      explanationNote:
        'Institutional coursework directly maps to modern frontend JavaScript & responsive layout architectures.',
    },
    {
      featureName: 'student_interest_cloud',
      displayName: 'Declared Career Interest: Cloud Architecture',
      shapValue: 0.16,
      impactDirection: 'POSITIVE',
      category: 'STUDENT_INTEREST',
      explanationNote:
        'Student-expressed career objective matches target industry demand for Full-Stack Cloud engineers.',
    },
    {
      featureName: 'skill_react_frontend',
      displayName: 'Self-Assessed Skill: React.js (Intermediate)',
      shapValue: 0.12,
      impactDirection: 'POSITIVE',
      category: 'EXISTING_SKILL',
      explanationNote:
        'Existing React component familiarity drastically shortens the development ramp-up time.',
    },
    {
      featureName: 'academic_dbms_score',
      displayName: 'Grade A in DBMS & Relational SQL (ERP: 84/100)',
      shapValue: 0.08,
      impactDirection: 'POSITIVE',
      category: 'ERP_ACADEMICS',
      explanationNote:
        'Relational data modeling foundations carry over directly into MongoDB schema design and query optimization.',
    },
  ],
  topNegativeFactors: [
    {
      featureName: 'skill_devops_containers',
      displayName: 'No Prior Docker / Containerization Experience',
      shapValue: -0.06,
      impactDirection: 'NEGATIVE',
      category: 'EXISTING_SKILL',
      explanationNote:
        'Model applied penalty for missing DevOps tools. Bridging this skill boosts employment readiness.',
      remedyElective: 'Docker for Developers Free Workshop (SKIT IoT Lab)',
      potentialBoost: 4.8,
    },
    {
      featureName: 'academic_low_cloud_credits',
      displayName: 'Cloud Computing Department Elective Pending',
      shapValue: -0.04,
      impactDirection: 'NEGATIVE',
      category: 'ERP_ACADEMICS',
      explanationNote: 'Elective 6CS5-11 (Cloud Computing) is queued for Semester 6/7 registration.',
      remedyElective: 'Enrol in upcoming elective: 6CS5-11 Cloud Computing',
      potentialBoost: 3.2,
    },
  ],
  learningPrerequisites: [
    'Review asynchronous JavaScript & Promises (ES6+)',
    'Understand RESTful API conventions & HTTP status codes',
    'Follow introductory Docker container tutorial (Dockerfile, docker-compose)',
  ],
};

export const mockExplanationsByStackId: Record<string, StackExplanation> = {
  'rec-001': mockExplanation,
  'rec-002': {
    recommendationId: 'rec-002',
    recommendationTitle: 'IoT Cloud Gateway & Smart Systems',
    baseConfidence: 0.48,
    summaryText:
      'Your CSE (IoT) specialization, 92% Microprocessor & IoT Sensors Lab grade, and Computer Networks coursework drove strong positive TreeSHAP attribution for edge-to-cloud telemetry engineering.',
    topPositiveFactors: [
      {
        featureName: 'academic_iot_embedded',
        displayName: 'Grade A+ in Microprocessor & IoT Sensors Lab (ERP: 92/100)',
        shapValue: 0.24,
        impactDirection: 'POSITIVE',
        category: 'ERP_ACADEMICS',
        explanationNote:
          'Hands-on microcontroller interfacing and lab accuracy strongly predict hardware-cloud integration success.',
      },
      {
        featureName: 'student_interest_iot',
        displayName: 'Declared Domain: IoT Device Cloud Integration',
        shapValue: 0.14,
        impactDirection: 'POSITIVE',
        category: 'STUDENT_INTEREST',
        explanationNote: 'Direct alignment with edge-to-cloud gateway and MQTT telemetry systems.',
      },
      {
        featureName: 'skill_iot_protocols',
        displayName: 'ERP Skill: Computer Networks & IoT Protocols',
        shapValue: 0.1,
        impactDirection: 'POSITIVE',
        category: 'EXISTING_SKILL',
        explanationNote: 'Networking fundamentals simplify MQTT broker setup and telemetry debugging.',
      },
    ],
    topNegativeFactors: [
      {
        featureName: 'skill_timeseries_db',
        displayName: 'No Prior Time-Series DB (InfluxDB) Exposure',
        shapValue: -0.05,
        impactDirection: 'NEGATIVE',
        category: 'EXISTING_SKILL',
        explanationNote: 'Sensor stream pipelines rely on time-indexed storage and downsampling.',
        remedyElective: 'SKIT IoT Telemetry & InfluxDB Mini-Lab Module',
        potentialBoost: 4.5,
      },
      {
        featureName: 'skill_embedded_cpp',
        displayName: 'Embedded C++ / FreeRTOS Proficiency Unverified',
        shapValue: -0.03,
        impactDirection: 'NEGATIVE',
        category: 'EXISTING_SKILL',
        explanationNote: 'Firmware concurrency patterns improve reliability on ESP32 nodes.',
        remedyElective: 'Embedded Firmware Practice Track (ESP-IDF)',
        potentialBoost: 3.6,
      },
    ],
    learningPrerequisites: [
      'Review I2C, SPI, and UART hardware communication basics',
      'Set up a local Mosquitto MQTT broker and test pub/sub topics',
      'Connect React WebSocket clients to live telemetry JSON streams',
    ],
  },
  'rec-003': {
    recommendationId: 'rec-003',
    recommendationTitle: 'Applied AI & Intelligent Web Services',
    baseConfidence: 0.45,
    summaryText:
      'Strong algorithmic foundations (82% DAA) and DBMS skills (84%) support AI backend engineering, while upgrading Python from Beginner to Intermediate represents the fastest confidence boost.',
    topPositiveFactors: [
      {
        featureName: 'academic_dsa_score',
        displayName: 'Grade A in Design & Analysis of Algorithms (ERP: 82/100)',
        shapValue: 0.17,
        impactDirection: 'POSITIVE',
        category: 'ERP_ACADEMICS',
        explanationNote: 'Algorithmic complexity intuition supports ML model optimization and data pipelines.',
      },
      {
        featureName: 'student_interest_ai',
        displayName: 'Declared Domain: Applied Artificial Intelligence',
        shapValue: 0.15,
        impactDirection: 'POSITIVE',
        category: 'STUDENT_INTEREST',
        explanationNote: 'Career goal matches end-to-end ML API engineering.',
      },
      {
        featureName: 'academic_dbms_ai',
        displayName: 'Grade A in DBMS (ERP: 84/100)',
        shapValue: 0.09,
        impactDirection: 'POSITIVE',
        category: 'ERP_ACADEMICS',
        explanationNote: 'Structured dataset curation and PostgreSQL persistence transfer directly.',
      },
    ],
    topNegativeFactors: [
      {
        featureName: 'skill_python_level',
        displayName: 'Python Currently Rated Beginner',
        shapValue: -0.08,
        impactDirection: 'NEGATIVE',
        category: 'EXISTING_SKILL',
        explanationNote: 'Model serving with FastAPI and scikit-learn requires fluent Python.',
        remedyElective: 'Complete Python Data Science & FastAPI Bootcamp (4 Weeks)',
        potentialBoost: 6.4,
      },
      {
        featureName: 'academic_ml_math',
        displayName: 'Linear Algebra & Probability Score (78/100)',
        shapValue: -0.03,
        impactDirection: 'NEGATIVE',
        category: 'ERP_ACADEMICS',
        explanationNote: 'Higher statistical comfort accelerates hyperparameter tuning and XAI interpretation.',
        remedyElective: 'Elective 6CS4-01: Machine Learning Foundations',
        potentialBoost: 3.8,
      },
    ],
    learningPrerequisites: [
      'Practice NumPy vectorization and Pandas DataFrame filtering',
      'Build a basic scikit-learn RandomForestClassifier pipeline',
      'Expose a JSON prediction endpoint using FastAPI and Pydantic',
    ],
  },
};

export function getExplanationForStack(stackId: string): StackExplanation {
  if (mockExplanationsByStackId[stackId]) {
    return mockExplanationsByStackId[stackId];
  }

  const stack = mockRecommendations.find((r) => r.id === stackId);
  if (!stack) {
    return { ...mockExplanation, recommendationId: stackId };
  }

  return {
    recommendationId: stack.id,
    recommendationTitle: stack.title,
    baseConfidence: Math.max(0.38, Number((stack.matchScore / 100 - 0.32).toFixed(2))),
    summaryText: `${stack.whyRecommendedSnippet} TreeSHAP analyzed your verified ERP marks, declared domains, and existing skill overlap across ${stack.technologies.length} stack components.`,
    topPositiveFactors: [
      {
        featureName: 'academic_overall_cgpa',
        displayName: 'Consistent Academic Standing (CGPA 8.42 / 10)',
        shapValue: 0.16,
        impactDirection: 'POSITIVE',
        category: 'ERP_ACADEMICS',
        explanationNote: 'Strong semester progression reduces ramp-up friction for intermediate and advanced tracks.',
      },
      {
        featureName: 'academic_os_systems',
        displayName: 'Grade A in Operating Systems & Lab (ERP: 78–88/100)',
        shapValue: 0.11,
        impactDirection: 'POSITIVE',
        category: 'ERP_ACADEMICS',
        explanationNote: 'Systems and architecture fundamentals support runtime tooling in this track.',
      },
      {
        featureName: 'skill_git_workflow',
        displayName: 'Verified Skill: Git & Version Control (Intermediate)',
        shapValue: 0.08,
        impactDirection: 'POSITIVE',
        category: 'EXISTING_SKILL',
        explanationNote: 'Collaborative version control readiness accelerates project execution.',
      },
    ],
    topNegativeFactors: [
      {
        featureName: `gap_primary_${stack.id}`,
        displayName: `Limited Hands-on Projects in ${stack.technologies[0]?.name ?? stack.title}`,
        shapValue: -0.07,
        impactDirection: 'NEGATIVE',
        category: 'EXISTING_SKILL',
        explanationNote: 'Building one guided capstone project using this stack significantly elevates model confidence.',
        remedyElective: `Complete Phase 1 of ${stack.title} Roadmap`,
        potentialBoost: 5.5,
      },
    ],
    learningPrerequisites: (stack.roadmap?.[0]?.topics ?? []).length
      ? stack.roadmap![0].topics
      : ['Review core domain fundamentals', 'Set up local development environment'],
  };
}
