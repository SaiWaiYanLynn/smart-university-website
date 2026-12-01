import { describe, expect, it } from 'vitest'
import { thb } from './format'

describe('thb', () => {
  it('writes the amount with a thousands separator and the currency', () => {
    expect(thb(12500)).toBe('12,500 THB')
    expect(thb(0)).toBe('0 THB')
  })
})
