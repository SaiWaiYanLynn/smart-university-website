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
