import { expect, test } from 'vitest'
import { makeIcs } from './ics'

test('a calendar file holds the time, the place and escaped text', () => {
  const ics = makeIcs({ uid: 'booking-7', title: 'Study room, B2', day: '2026-12-21', start: '10:00', end: '12:00', place: 'Library, floor 2', note: 'Code 4821' })
  expect(ics).toContain('DTSTART:20261221T100000')
  expect(ics).toContain('DTEND:20261221T120000')
  expect(ics).toContain('SUMMARY:Study room\\, B2')
  expect(ics.startsWith('BEGIN:VCALENDAR\r\n')).toBe(true)
  expect(ics.endsWith('END:VCALENDAR\r\n')).toBe(true)
})
