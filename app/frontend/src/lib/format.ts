export const thb = (n: number) => `${n.toLocaleString('en-US')} THB`

export const stamp = (iso: string) => new Date(iso).toLocaleString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false })
