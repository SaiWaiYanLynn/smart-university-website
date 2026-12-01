import { fireEvent, render, screen } from '@testing-library/react'
import { useState } from 'react'
import { describe, expect, it } from 'vitest'
import { Dialog, FilterChips, TextField } from './ui'

function Harness() {
  const [open, setOpen] = useState(true)
  return (
    <>
      <button onClick={() => setOpen(true)}>Open</button>
      <Dialog open={open} title="Cancel this booking?" onClose={() => setOpen(false)} actions={<button data-autofocus onClick={() => setOpen(false)}>Keep booking</button>}>Body text</Dialog>
    </>
  )
}

describe('Dialog', () => {
  it('is announced as a dialog, focuses the safe button and closes on Escape', () => {
    render(<Harness />)
    expect(screen.getByRole('dialog', { name: 'Cancel this booking?' })).toBeInTheDocument()
    expect(screen.getByText('Keep booking')).toHaveFocus()
    fireEvent.keyDown(document, { key: 'Escape' })
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })
})

describe('TextField', () => {
  it('links the label, marks an error and shows the message', () => {
    render(<TextField label="Password" error="The password is not correct." />)
    const input = screen.getByLabelText('Password')
    expect(input).toHaveAttribute('aria-invalid', 'true')
    expect(screen.getByText('The password is not correct.')).toBeInTheDocument()
  })
})

describe('FilterChips', () => {
  it('marks the chosen chip and reports a click', () => {
    let chosen = 'all'
    render(<FilterChips label="Filter" value="all" onChange={(k) => { chosen = k }} items={[{ key: 'all', label: 'All', count: 3 }, { key: 'past', label: 'Past', count: 1 }]} />)
    expect(screen.getByRole('button', { name: /All/ })).toHaveAttribute('aria-pressed', 'true')
    fireEvent.click(screen.getByRole('button', { name: /Past/ }))
    expect(chosen).toBe('past')
  })
})
