const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const mongoose = require('mongoose');

const StudentProfile = require('../src/models/StudentProfile');
const ERPRecord = require('../src/models/ERPRecord');
const { isDatabaseConnected } = require('../src/config/database');

test('StudentProfile validates valid payload and rejects duplicate interest priorities or domains', async () => {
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

  await assert.doesNotReject(() => validProfile.validate());

  const dupPriorityProfile = new StudentProfile({
    userId: 'stu_dup_prio',
    displayName: 'Test Student',
    college: 'SKIT Jaipur',
    interests: [
      { domain: 'Cloud & DevOps', priority: 1 },
      { domain: 'AI & ML', priority: 1 },
    ],
  });
  await assert.rejects(
    () => dupPriorityProfile.validate(),
    (err) => Boolean(err?.errors?.interests)
  );

  const dupDomainProfile = new StudentProfile({
    userId: 'stu_dup_dom',
    displayName: 'Test Student',
    college: 'SKIT Jaipur',
    interests: [
      { domain: 'Web Development', priority: 1 },
      { domain: 'web development', priority: 2 },
    ],
  });
  await assert.rejects(
    () => dupDomainProfile.validate(),
    (err) => Boolean(err?.errors?.interests)
  );
});

test('StudentProfile enforces skill enums and integer weeklyStudyHours constraints', async () => {
  const invalidProfile = new StudentProfile({
    userId: 'stu_bad_enum',
    displayName: 'Test Student',
    college: 'SKIT Jaipur',
    skills: [{ name: 'Python', level: 'EXPERT', source: 'UNKNOWN_SRC' }],
    preferences: { weeklyStudyHours: 4.5, learningPace: 'TURBO' },
  });

  await assert.rejects(
    () => invalidProfile.validate(),
    (err) =>
      Boolean(err?.errors['skills.0.level'])
      && Boolean(err?.errors['skills.0.source'])
      && Boolean(err?.errors['preferences.weeklyStudyHours'])
      && Boolean(err?.errors['preferences.learningPace'])
  );
});

test('ERPRecord validates cgpa <= cgpaScale, subject bounds, and declares required indexes', async () => {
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

  await assert.doesNotReject(() => validRecord.validate());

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

  await assert.rejects(
    () => badCgpaRecord.validate(),
    (err) => Boolean(err?.errors?.cgpa) && Boolean(err?.errors['subjects.0.score'])
  );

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
