// Sample content of the public site of the fictional Thales University. Photos live in /public/photos.
export type Program = { slug: string; title: string; level: string; years: number; credits: number; tuition: number; entry: string; about: string; courses: string[] }
export type Faculty = { slug: string; name: string; photo: string; alt: string; dean: string; about: string; programs: Program[] }
export type Article = { slug: string; date: string; category: string; title: string; summary: string; photo: string; alt: string; body: string[] }

export const FACULTIES: Faculty[] = [
  {
    slug: 'ict', name: 'Faculty of Information and Communication Technology', photo: 'faculty-ict', alt: 'Students coding on laptops in a bright computer lab',
    dean: 'Assoc. Prof. Dr. Nattaya Wongsakul',
    about: 'The faculty teaches software, networks and data systems. Students work in labs from the first year and finish with a project for a real client.',
    programs: [
      { slug: 'bsc-ict', title: 'BSc Information and Communication Technology', level: 'Undergraduate', years: 4, credits: 132, tuition: 12500, entry: 'High school diploma with mathematics',
        about: 'A broad degree that covers programming, networks, databases and information security.', courses: ['Programming Fundamentals', 'Data Structures', 'Computer Networks', 'Database Systems', 'Information Security'] },
      { slug: 'bsc-cybersecurity', title: 'BSc Cybersecurity', level: 'Undergraduate', years: 4, credits: 132, tuition: 13000, entry: 'High school diploma with mathematics',
        about: 'Students learn to protect systems, find weaknesses and respond to attacks in a safe lab.', courses: ['Network Defense', 'Ethical Hacking', 'Cryptography', 'Digital Forensics', 'Security Policy'] },
      { slug: 'msc-data-science', title: 'MSc Data Science', level: 'Postgraduate', years: 2, credits: 36, tuition: 18000, entry: 'Bachelor degree and one year of work or a research paper',
        about: 'Machine learning, statistics and data engineering, with a thesis on real data.', courses: ['Statistical Learning', 'Machine Learning', 'Data Engineering', 'Data Visualization', 'Thesis'] },
    ],
  },
  {
    slug: 'engineering', name: 'Faculty of Engineering', photo: 'faculty-engineering', alt: 'Students building a small robot at a workshop bench',
    dean: 'Prof. Dr. Somchai Rattanakul',
    about: 'The faculty gives students workshop time in every semester. Teams build and test their own machines and programs.',
    programs: [
      { slug: 'beng-software', title: 'BEng Software Engineering', level: 'Undergraduate', years: 4, credits: 138, tuition: 14000, entry: 'High school diploma with mathematics and physics',
        about: 'Design, build and test large software systems in teams, with two industry projects.', courses: ['Software Design', 'Software Testing', 'Web Engineering', 'Mobile Applications', 'Project Management'] },
      { slug: 'beng-electrical', title: 'BEng Electrical and Electronics Engineering', level: 'Undergraduate', years: 4, credits: 138, tuition: 14000, entry: 'High school diploma with mathematics and physics',
        about: 'Circuits, power and embedded systems, from the first lab to a final prototype.', courses: ['Circuit Analysis', 'Digital Electronics', 'Embedded Systems', 'Power Systems', 'Control Systems'] },
    ],
  },
  {
    slug: 'business', name: 'Faculty of Business and Management', photo: 'faculty-business', alt: 'Students presenting a chart in a seminar room',
    dean: 'Assoc. Prof. Dr. Pimchanok Siriwat',
    about: 'Classes use real cases from Thai and regional companies. Every student completes a placement or a consulting project.',
    programs: [
      { slug: 'bba', title: 'Bachelor of Business Administration', level: 'Undergraduate', years: 4, credits: 126, tuition: 11000, entry: 'High school diploma',
        about: 'Management, marketing, finance and accounting, with a choice of a focus in year three.', courses: ['Principles of Management', 'Marketing', 'Financial Accounting', 'Business Law', 'Operations'] },
      { slug: 'mba', title: 'Master of Business Administration', level: 'Postgraduate', years: 2, credits: 42, tuition: 20000, entry: 'Bachelor degree and two years of work',
        about: 'A part-time evening program for working managers, with a consulting project in the last term.', courses: ['Strategy', 'Leadership', 'Corporate Finance', 'Digital Business', 'Consulting Project'] },
    ],
  },
  {
    slug: 'science', name: 'Faculty of Science and Health', photo: 'faculty-science', alt: 'Students working with microscopes in a science lab',
    dean: 'Prof. Dr. Araya Chaiyasit',
    about: 'Teaching labs, a field station and a partner hospital give students practice before they graduate.',
    programs: [
      { slug: 'bsc-biotechnology', title: 'BSc Biotechnology', level: 'Undergraduate', years: 4, credits: 132, tuition: 13500, entry: 'High school diploma with biology and chemistry',
        about: 'Cell biology, genetics and laboratory methods, with a research project in the last year.', courses: ['Cell Biology', 'Genetics', 'Biochemistry', 'Laboratory Methods', 'Research Project'] },
      { slug: 'bsc-public-health', title: 'BSc Public Health', level: 'Undergraduate', years: 4, credits: 130, tuition: 13500, entry: 'High school diploma with biology',
        about: 'Health systems, disease prevention and community work, with practice in a partner hospital.', courses: ['Epidemiology', 'Health Policy', 'Nutrition', 'Community Health', 'Field Practice'] },
    ],
  },
]

export const PROGRAMS: Program[] = FACULTIES.flatMap((f) => f.programs)

export const NEWS: Article[] = [
  { slug: 'final-exams-21-december', date: '7 December 2026', category: 'Academic', title: 'Final exams begin on 21 December', photo: 'news-exams', alt: 'Students sitting an exam in a large hall',
    summary: 'Check your timetable, and pay any outstanding balance first.',
    body: ['The final exams of Semester 1/2026 begin on Monday 21 December and end on Friday 8 January 2027. Each student can see the room and time of every exam in the Studies page of the portal.',
      'A student with an unpaid balance cannot sit an exam in some cases. Tuition is due on 18 December. Please pay by bank transfer and send the slip to the assistant, so Student Services can record it.',
      'If you miss an exam because of illness or an emergency, send a make-up request with a document within 3 working days. Section 3.1 of the Student Handbook explains the steps.'] },
  { slug: 'library-extended-hours', date: '4 December 2026', category: 'Campus', title: 'Library extended hours', photo: 'news-library-hours', alt: 'The university library in the evening with lights on',
    summary: 'The Library stays open until 22:00 from 14 December to the end of the exam period.',
    body: ['From 14 December the Library closes at 22:00 instead of 20:00. The change lasts until the end of the exam period on 8 January.',
      'Silent floors stay silent. Group work is allowed on the ground floor and in the Learning Commons. You can borrow up to 5 books for 14 days, and you can renew a loan two times if no one waits for the book.'] },
  { slug: 'study-rooms-learning-commons', date: '1 December 2026', category: 'Library', title: 'Study rooms in Learning Commons', photo: 'news-study-rooms', alt: 'Four students in a glass study room with a whiteboard',
    summary: 'Rooms C1 and C2 are bookable through the assistant.',
    body: ['Two new study rooms, C1 and C2, are open in the Learning Commons. Each room has a whiteboard, a screen and seats for up to 8 people.',
      'You book a room in the portal or by chat with the assistant. A booking is a slot of two hours. You can cancel up to 2 hours before the start. Nothing is booked until you say yes.'] },
  { slug: 'scholarship-applications', date: '27 November 2026', category: 'Scholarships', title: 'Scholarship applications open for Semester 2', photo: 'news-scholarship', alt: 'A student receives a certificate at an outdoor ceremony',
    summary: 'Merit and need-based awards cover 25 to 100 percent of tuition.',
    body: ['Applications for the Semester 2/2026 scholarships are open until 8 January. The University offers merit awards for a grade point average of 3.50 or higher and need-based awards for students in financial difficulty.',
      'An award covers 25, 50 or 100 percent of tuition. A student keeps the award by passing all courses and staying above a grade point average of 3.00. Send your documents to Student Services.'] },
  { slug: 'open-day-january', date: '20 November 2026', category: 'Admissions', title: 'Open Day on 16 January', photo: 'news-open-day', alt: 'Families walking through a campus courtyard with stalls',
    summary: 'Visit the campus, meet the faculties and ask about admission for 2027.',
    body: ['The next Open Day is on Saturday 16 January 2027 from 09:00 to 16:00. Each faculty runs a stall and a short talk, and student guides lead campus tours every hour.',
      'Applicants can bring their school records to ask about entry rules and scholarships. Entry is free and no booking is needed.'] },
  { slug: 'career-fair-2026', date: '12 November 2026', category: 'Careers', title: 'Career Fair brings 40 companies to campus', photo: 'news-career-fair', alt: 'Students speaking with company representatives in a hall',
    summary: 'Final-year students met employers from software, engineering, health and finance.',
    body: ['Forty companies took part in the Career Fair on 11 November. More than 1,200 students visited, and 18 companies offered interviews on the spot.',
      'The Career Office keeps a list of the companies and their open posts. Final-year students can ask for a tuition payment letter or an enrollment certificate for an application through the assistant.'] },
  { slug: 'robotics-club-regional-prize', date: '8 November 2026', category: 'Students', title: 'Robotics Club wins the regional prize', photo: 'faculty-engineering', alt: 'Students building a small wheeled robot in the engineering workshop',
    summary: 'A team of five students won first place with a robot that sorts parcels.',
    body: ['The Robotics Club of the Faculty of Engineering won first place at the regional student robot contest. The team of five students built a small robot that sorts parcels by colour and size.',
      'The team worked in the engineering workshop for twelve weeks. Students of all faculties can join the club. It meets on Wednesday evening, and the workshop lends the tools.',
      'The faculty will show the robot at the Open Day on 16 January 2027.'] },
  { slug: 'new-biotechnology-laboratory', date: '3 November 2026', category: 'Faculty', title: 'A new biotechnology laboratory opens', photo: 'faculty-science', alt: 'Students using microscopes in a clean teaching laboratory',
    summary: 'The Faculty of Science and Health adds a teaching laboratory with 24 places.',
    body: ['The Faculty of Science and Health opened a new teaching laboratory for the BSc Biotechnology program. The room has 24 places, new microscopes and a shared cold room.',
      'Students of the second year start their laboratory methods course there in Semester 2. The faculty keeps two evenings a week free for student projects.',
      'Students of other programs can ask the faculty office for a visit.'] },
  { slug: 'free-tutoring-learning-commons', date: '28 October 2026', category: 'Library', title: 'Free tutoring in the Learning Commons', photo: 'campus-study-spaces', alt: 'Students studying together at a table in the Learning Commons',
    summary: 'Senior students help with writing and mathematics on weekday afternoons.',
    body: ['The help desk of the Learning Commons now offers free tutoring. Senior students help with academic writing, statistics and calculus from 13:00 to 17:00 on weekdays.',
      'No booking is needed for a short question. For a longer session, book a study room in the portal or ask the assistant.',
      'The service is free for every student of the University.'] },
]

export const CAMPUS = [
  { slug: 'library', title: 'University library', photo: 'campus-library', alt: 'Students reading at tables beside tall bookshelves',
    text: 'More than 120,000 books and journals, silent floors and a group floor. Open 08:00 to 20:00, and until 22:00 in the exam period.' },
  { slug: 'learning-commons', title: 'Learning Commons', photo: 'campus-study-spaces', alt: 'Three students working together at a study table',
    text: 'Bookable study rooms, group tables and a help desk for writing and mathematics. Open every day from 08:00 to 20:00.' },
  { slug: 'student-life', title: 'Campus life', photo: 'campus-student-life', alt: 'Students talking in a shaded campus courtyard',
    text: 'Over 60 clubs, from robotics to Thai dance. Clubs meet in the evening and show their work at the Open Day.' },
  { slug: 'cafeteria', title: 'Cafeteria and canteen', photo: 'campus-cafeteria', alt: 'Students eating lunch at long tables in an open-air canteen',
    text: 'Eight food stalls with Thai, Halal and vegetarian meals from 35 THB. Open 07:00 to 19:00.' },
  { slug: 'sports', title: 'Sports and fitness', photo: 'campus-sports', alt: 'Students playing football on a green field',
    text: 'A football field, courts, a pool and a gym. Students use them free with a student card from 06:00 to 21:00.' },
]

export const FACTS: [string, string][] = [
  ['Founded', '1998'], ['Campus', '42 hectares'], ['Library', '120,000 books and journals'], ['Student clubs', '60+'],
  ['Bookable study rooms', '4, in the portal'], ['Languages of study', 'English and Thai'],
]

// ---------- Admissions, calendar and contact (sample data, consistent with the handbook) ----------
export const ADMISSION_STEPS: [string, string][] = [
  ['Choose a program', 'Read the nine programs and check the entry rule and the tuition of each one.'],
  ['Prepare your documents', 'You need a certified transcript, a copy of your ID or passport, a photo and the proof of your English level.'],
  ['Send the application', 'Send the form and the documents to Admissions before the round closes. The application fee is 500 THB.'],
  ['Wait for the decision', 'Admissions answers in 10 working days. Admitted students pay the first tuition and activate their account.'],
]

export const REQUIREMENTS: { level: string; items: string[] }[] = [
  { level: 'Bachelor programs', items: ['High school diploma or an equal certificate', 'Mathematics in the last two years for ICT, Cybersecurity, Engineering and Science programs', 'English level B1 or an interview with the faculty', 'Certified transcript of the last three years'] },
  { level: 'Master programs', items: ['Bachelor degree in a related field with a grade point average of at least 2.50', 'MSc Data Science: one year of work or one research paper', 'MBA: two years of work experience', 'English level B2 or a written test at the University'] },
  { level: 'International students', items: ['Passport and the visa rules of Thailand', 'Certified translation of every document that is not in English or Thai', 'Proof of money for the first year of study', 'Request the visa letter from the Registrar after you pay the first tuition'] },
]

export const ROUNDS: [string, string, string][] = [
  ['Round 1', '4 January to 31 March 2027', 'Answer by 30 April 2027'],
  ['Round 2', '1 April to 31 May 2027', 'Answer by 25 June 2027'],
  ['Late round', '1 June to 15 July 2027', 'Only if seats stay free'],
]

export const FAQ: [string, string][] = [
  ['Can I apply for more than one program?', 'Yes. You can name two programs in one application. You pay the application fee once.'],
  ['Is there a scholarship for new students?', 'Yes. The University gives merit awards for a high school average of 3.50 or more, and need-based awards. An award covers 25, 50 or 100 percent of tuition.'],
  ['How much is the tuition?', 'Tuition runs from 11,000 to 20,000 THB for each semester, by program. The Programs page lists the amount for each program.'],
  ['Can I visit the campus before I apply?', 'Yes. The next Open Day is on 16 January 2027. The campus is also open to visitors on weekdays from 09:00 to 16:00.'],
  ['What if I withdraw after I pay?', 'If you withdraw in the first two weeks of a semester, you get 80 percent of the tuition back. After that there is no refund.'],
  ['Do you teach in English?', 'Yes. Every program is taught in English. Thai language courses are open to every student.'],
]

export const CALENDAR: { term: string; events: [string, string][] }[] = [
  { term: 'Semester 1/2026', events: [['18 December 2026', 'Tuition payment deadline'], ['21 December 2026 to 8 January 2027', 'Final exams. The Library stays open until 22:00'], ['1 January 2027', 'New Year holiday. Offices are closed']] },
  { term: 'Semester 2/2026', events: [['8 January 2027', 'Scholarship applications close. Last day of the final exams'], ['11 January 2027', 'Classes begin'], ['16 January 2027', 'Open Day for applicants'], ['22 January 2027', 'Last day to add or drop a course'], ['8 to 12 March 2027', 'Midterm exams'], ['19 March 2027', 'Last day to withdraw from a course'], ['13 to 15 April 2027', 'Songkran holiday'], ['30 April 2027', 'Classes end'], ['3 to 14 May 2027', 'Final exams']] },
  { term: 'Admissions 2027', events: [['4 January 2027', 'Round 1 opens'], ['1 April 2027', 'Round 2 opens'], ['1 June 2027', 'Late round opens'], ['9 August 2027', 'Semester 1/2027 begins']] },
]

export const OFFICES: { name: string; where: string; hours: string; email: string; phone: string; about: string }[] = [
  { name: 'Admissions', where: 'Building 1, ground floor', hours: 'Weekdays 08:30 to 16:30', email: 'admissions@thales.example', phone: '+66 2 555 0101', about: 'Questions about programs, rounds, documents and scholarships for new students.' },
  { name: 'Registrar', where: 'Building 1, room 102', hours: 'Weekdays 08:30 to 16:30', email: 'registrar@thales.example', phone: '+66 2 555 0102', about: 'Transcripts, certificates, grade appeals, leave of absence and visa letters.' },
  { name: 'Student Services', where: 'Learning Commons, floor 1', hours: 'Weekdays 09:00 to 16:00', email: 'services@thales.example', phone: '+66 2 555 0103', about: 'Counselling, advisor appointments, student ID cards and payment slips.' },
  { name: 'Library', where: 'Library building', hours: 'Weekdays 08:00 to 20:00, until 22:00 in exam weeks', email: 'library@thales.example', phone: '+66 2 555 0104', about: 'Loans, renewals, study rooms and help with research.' },
  { name: 'IT Help Desk', where: 'Building 1, room 105', hours: 'Weekdays 08:30 to 16:30', email: 'ithelp@thales.example', phone: '+66 2 555 0105', about: 'Wi-Fi, the portal, the University email and forgotten passwords. Bring your student ID card.' },
  { name: 'Finance Office', where: 'Building 1, room 108', hours: 'Weekdays 09:00 to 15:30', email: 'finance@thales.example', phone: '+66 2 555 0106', about: 'Tuition, late fees, refunds and the bank transfer details.' },
]

export const VOICES: { name: string; study: string; quote: string }[] = [
  { name: 'Nattapong S.', study: 'BSc ICT, year 3', quote: 'I booked a study room and asked for a transcript in one chat. I did not need to find three different pages.' },
  { name: 'Kanya P.', study: 'BBA, year 3', quote: 'The assistant told me the rule and the section of the handbook. Then I knew where to read more.' },
  { name: 'Aye C.', study: 'BSc ICT, year 2', quote: 'I can see the state of every request, so I stopped asking the office if my certificate was ready.' },
]
