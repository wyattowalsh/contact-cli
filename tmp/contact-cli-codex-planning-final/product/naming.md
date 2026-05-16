# Naming Review

## Decision

Use a neutral planning name for now:

| Surface | Decision |
|---|---|
| Product label | Contact CLI |
| Command | `ct` |
| Python import package | `contact_cli` |
| Distribution candidate | `contact-cli` |
| Brand | TBD after clearance |

## Why not a stronger brand yet?

The naming pass considered short, memorable options such as `kith`, `cardex`, `rolo`, `folk`, and `carta`. Several are attractive but have brand, product, or search-collision risk. `ct` is short, scriptable, and predictable for a CLI. It is not a final brand.

## Candidate notes

| Candidate | Verdict | Reason |
|---|---|---|
| `ct` | Use for executable | Short, neutral, scriptable. Needs conflict handling with any existing local command. |
| `contact-cli` | Use as package/project label | Descriptive and clear. Less brandable. |
| `kith` | Do not use as final brand without legal review | Strong semantic fit, but visible collision risk. |
| `folk` | Avoid | Collision with existing CRM category/product naming. |
| `rolo` | Avoid | Candy/legacy address-book associations. |
| `cardex` | Possible codename only | Contact-card semantics, but less natural. |

## Naming rules for implementation

- Do not hardcode a brand throughout domain code.
- Keep CLI binary and import package stable: `ct`, `contact_cli`.
- Put future product brand in metadata/config only.
- Do not rename database tables around a brand.
