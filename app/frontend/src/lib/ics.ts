/** Builds a calendar file for one event, so a student can add a booking to the phone or the laptop calendar. Times are local. */
const stampOf = (day: string, time: string) => `${day.replaceAll('-', '')}T${time.replace(':', '')}00`
const escape = (s: string) => s.replace(/[\;,]/g, (c) => `\\${c}`).replace(/\n/g, '\\n')

export function makeIcs(e: { uid: string; title: string; day: string; start: string; end: string; place: string; note: string }): string {
  return [
    'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Thales University//Student portal//EN', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT',
    `UID:${e.uid}@thales.example`, `DTSTAMP:${stampOf(e.day, '0000')}`,
    `DTSTART:${stampOf(e.day, e.start)}`, `DTEND:${stampOf(e.day, e.end)}`,
    `SUMMARY:${escape(e.title)}`, `LOCATION:${escape(e.place)}`, `DESCRIPTION:${escape(e.note)}`,
    'END:VEVENT', 'END:VCALENDAR',
  ].join('\r\n') + '\r\n'
}

export function downloadIcs(name: string, content: string) {
  const url = URL.createObjectURL(new Blob([content], { type: 'text/calendar;charset=utf-8' }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  a.click()
  URL.revokeObjectURL(url)
}
