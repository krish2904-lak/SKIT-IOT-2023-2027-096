const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const mongoose = require('mongoose');

const StudentProfile = require('../src/models/StudentProfile');
const ERPRecord = require('../src/models/ERPRecord');
const { isDatabaseConnected } = require('../src/config/database');

test('StudentProfile validates valid payload and rejects duplicate interest priorities or domains', () => {
  const validProfile = new StudentProfile({
    userId: 'stu_saloni_096',
    displayName: 'Saloni Jain',
    college: 'SKIT Jaipur',
    skills: [
      { name: 'Python', level: 'ADVANCED', source: 'SELF_REPORTED' },
      { name: 'Docker', level: 'INTERMEDIATE', source: 'RESUME_PARSED' },
    ],
    interests: [
      { domain: 'Cloud & DevOps', priority: 1 },
      { domain: 'AI & ML', priority: 2 },
    ],
    preferences: {
      preferredCareer: 'QA & DevOps Engineer',
      preferredDomains: ['Cloud & DevOps'],
      weeklyStudyHours: 10,
      learningPace: 'BALANCED',
    },
  });

  assert.equal(validProfile.validateSync(), undefined);

  const dupPriorityProfile = new StudentProfile({
    userId: 'stu_dup_prio',
    displayName: 'Test Student',
    college: 'SKIT Jaipur',
    interests: [
      { domain: 'Cloud & DevOps', priority: 1 },
      { domain: 'AI & ML', priority: 1 },
    ],
  });
  const prioErr = dupPriorityProfile.validateSync();
  assert.ok(prioErr?.errors?.interests);

  const dupDomainProfile = new StudentProfile({
    userId: 'stu_dup_dom',
    displayName: 'Test Student',
    college: 'SKIT Jaipur',
    interests: [
      { domain: 'Web Development', priority: 1 },
      { domain: 'web development', priority: 2 },
    ],
  });
  const domErr = dupDomainProfile.validateSync();
  assert.ok(domErr?.errors?.interests);
});

test('StudentProfile enforces skill enums and integer weeklyStudyHours constraints', () => {
  const invalidProfile = new StudentProfile({
    userId: 'stu_bad_enum',
    displayName: 'Test Student',
    college: 'SKIT Jaipur',
    skills: [{ name: 'Python', level: 'EXPERT', source: 'UNKNOWN_SRC' }],
    preferences: { weeklyStudyHours: 4.5, learningPace: 'TURBO' },
  });

  const err = invalidProfile.validateSync();
  assert.ok(err?.errors['skills.0.level']);
  assert.ok(err?.errors['skills.0.source']);
  assert.ok(err?.errors['preferences.weeklyStudyHours']);
  assert.ok(err?.errors['preferences.learningPace']);
});

test('ERPRecord validates cgpa <= cgpaScale, subject bounds, and declares required indexes', () => {
  const profileId = new mongoose.Types.ObjectId();

  const validRecord = new ERPRecord({
    profileId,
    source: 'SKIT_ERP',
    externalStudentId: '23ESKIT096',
    branch: 'CSE (IoT)',
    semester: 7,
    academicYear: '2026-2027',
    cgpa: 8.85,
    cgpaScale: 10,
    attendancePercent: 91.5,
    syncStatus: 'SYNCED',
    subjects: [
      {
        courseCode: 'CS701',
        name: 'Cloud Computing',
        semester: 7,
        credits: 4,
        score: 92,
        attendancePercent: 95,
      },
    ],
  });

  assert.equal(validRecord.validateSync(), undefined);

  const badCgpaRecord = new ERPRecord({
    profileId,
    source: 'SKIT_ERP',
    externalStudentId: '23ESKIT096',
    branch: 'CSE (IoT)',
    semester: 7,
    academicYear: '2026-2027',
    cgpa: 10.5,
    cgpaScale: 10,
    subjects: [{ courseCode: 'CS701', name: 'Cloud Computing', semester: 7, credits: 4, score: 105 }],
  });

  const err = badCgpaRecord.validateSync();
  assert.ok(err?.errors?.cgpa);
  assert.ok(err?.errors['subjects.0.score']);

  const indexes = ERPRecord.schema.indexes().map(([fields]) => Object.keys(fields));
  assert.ok(indexes.some((keys) => keys.includes('profileId') && keys.includes('syncedAt')));
  assert.ok(indexes.some((keys) => keys.includes('source') && keys.includes('externalStudentId')));
});

test('database config reports disconnected by default and rejects missing MONGODB_URI on connect', () => {
  assert.equal(isDatabaseConnected(), false);

  const dbPath = path.resolve(__dirname, '../src/config/database.js');
  const script = `
    process.env.MONGODB_URI = '';
    const { connectToDatabase } = require(${JSON.stringify(dbPath)});
    connectToDatabase()
      .then(() => process.exit(2))
      .catch((err) => {
        if (!/MONGODB_URI is required/.test(err.message)) process.exit(3);
        process.exit(0);
      });
  `;
  execFileSync(process.execPath, ['-e', script], {
    env: { ...process.env, MONGODB_URI: '' },
    stdio: 'pipe',
  });
});
