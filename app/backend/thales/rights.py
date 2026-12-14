"""What each staff unit may do. A unit is a department of the University. The unit of the account decides the rights.

The rights are:
  chats     take over a student chat, reply, release it
  requests  see the document requests and move them to the next state
  payments  see the unpaid fees, record a payment, send a fee reminder
  library   see the library loans that are due or overdue
  audit     read the whole audit log. Every other unit reads only the records of its own rights.
Student Services is the front desk. It keeps the rights that the prototype always gave to all staff.
"""
UNITS: dict[str, set[str]] = {
    'Student Services': {'chats', 'requests', 'payments', 'audit'},
    'Registrar': {'requests'},
    'Finance': {'payments'},
    'Library': {'library'},
}
OWNER = {'chats': 'Student Services', 'requests': 'the Registrar or Student Services', 'payments': 'Finance or Student Services',
         'library': 'the Library', 'audit': 'Student Services'}
# The audit records that a unit may read, by the start of the action name.
AUDIT_PREFIXES = {'chats': ('conversation.', 'slip.'), 'requests': ('request.',), 'payments': ('payment.', 'reminder.', 'slip.'), 'library': ('loan.',)}
DESCRIPTION = {
    'chats': ('Student chats that were passed to staff', 'Take over, reply and release a chat'),
    'requests': ('Document requests', 'Move a request to the next state, after a confirm'),
    'payments': ('Unpaid fees and the charge of a student', 'A payment record or a fee reminder, after your yes'),
    'library': ('Library loans that are due or overdue', 'Nothing yet. This unit only reads'),
}


def rights_of(user) -> set[str]:
    return set(UNITS.get(user['unit'] or '', set())) if user['role'] == 'staff' else set()  # an instructor has no staff right


def can(user, right: str) -> bool:
    return right in rights_of(user)


def audit_prefixes(user) -> tuple[str, ...] | None:
    """None means every record. Otherwise the records of the rights of the unit."""
    have = rights_of(user)
    if 'audit' in have:
        return None
    return tuple(p for r in sorted(have) for p in AUDIT_PREFIXES.get(r, ()))


def describe(user) -> dict:
    if user['role'] == 'instructor':
        return {'unit': user['unit'], 'rights': ['teaching'], 'can_read': ['Your own classes and their attendance', 'Your advisees: grades, fees and requests'],
                'can_change': ['An absence warning to students of your own class, after your yes'], 'cannot': ['Classes of other instructors', 'Payments and library loans', 'Student chats']}
    have = [r for r in ('chats', 'requests', 'payments', 'library') if r in rights_of(user)]
    read = [DESCRIPTION[r][0] for r in have]
    change = [DESCRIPTION[r][1] for r in have if not DESCRIPTION[r][1].startswith('Nothing')]
    cannot = [DESCRIPTION[r][0] for r in ('chats', 'requests', 'payments', 'library') if r not in have]
    return {'unit': user['unit'], 'rights': sorted(rights_of(user)), 'can_read': read, 'can_change': change or ['Nothing. This unit only reads'], 'cannot': cannot}
