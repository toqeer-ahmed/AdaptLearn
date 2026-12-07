/**
 * Pre-configured test persona accounts for local evaluation and rapid testing.
 * These personas match the cryptographic database seeds in backend/app/repositories/user_repository.py.
 * Passwords are verified against salted bcrypt hashes on the FastAPI backend.
 */
export const PRESET_USERS = {
  student: {
    user_id: 101,
    name: 'Alice Student',
    email: 'alice@student.adaptlearn.edu',
    password: 'Password123!',
    role: 'student',
    description: 'Enrolled student in Course #1. Exercises quiz attempts, recommendations, and student dashboard.',
  },
  instructor: {
    user_id: 1,
    name: 'Prof. Ada Lovelace',
    email: 'lovelace@instructor.adaptlearn.edu',
    password: 'Password123!',
    role: 'instructor',
    description: 'Owner of Course #1. Full access to question bank authoring, quiz publishing, and cohort analytics.',
  },
  nonOwnerInstructor: {
    user_id: 2,
    name: 'Prof. Alan Turing',
    email: 'turing@instructor.adaptlearn.edu',
    password: 'Password123!',
    role: 'instructor',
    description: 'Instructor non-owner of Course #1. Exercises 403 Forbidden course-isolation authorization guards.',
  },
};
