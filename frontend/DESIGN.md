# MediCare design rules

These rules keep every page consistent. All styles live in `css/app.css`, which starts with the tokens below. Reuse the tokens and shared classes, and don't add one-off colours or sizes.

## Colour

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `--bg` | #FAFAF7 | #1C1915 | Page background |
| `--surface` | #FFFFFF | #28231D | Cards, menus, modals |
| `--text` | #12201F | #F1E8D6 | Body text and headings |
| `--text-3` | #56635F | #B6AB98 | Muted text |
| `--border` | #E3E5DF | #3F382F | Card and table borders |
| `--accent` | #0F766E | #F1E8D6 | Primary buttons, selection, focus |
| `--on-accent` | #FFFFFF | #1C1915 | Text on the primary colour |
| `--accent-text` | #0F766E | #2DD4BF | Links and icons |
| `--sidebar`, `--topbar` | #FFFFFF, page bg | #2A2119 | App shell: sidebar and top bar |

- Dark mode uses a warm dark ramp, cream text on a deep warm brown, with cards a clear step lighter than the page, with no green in the surfaces. Its primary buttons are cream with dark text, and teal is kept for links, icons and charts. The sidebar and top bar share a warm brown tint, so the shell frames the page.

- Red (`--red`) is only for errors and destructive actions. Amber (`--amber`) is only for warnings.
- Status badges keep fixed meanings: green means done or paid, blue means booked, red means cancelled, and gray is neutral.
- No gradients, gradient text, glows, blurred shapes, background grids or moving strips.

## Type

- Headings use Bricolage Grotesque (`--font-head`) and body text uses Inter (`--font-body`).
- One type scale with seven sizes: 13, 14, 16, 20, 28 and 40px, plus a fluid 40 to 64px for the main headline (`--t-xs` to `--t-3xl`).
- Body text is 16px. Small text never goes below 13px.
- Sections don't get small coloured labels above their headings, and labels aren't set in uppercase.

## Space and shape

- Spacing comes in multiples of 8px: `--s1` (8px), `--s2` (16px), `--s3` (24px), `--s4` (32px) and up.
- Buttons and inputs have 8px corners (`--r-control`) and cards have 12px corners (`--r-card`).
- Depth comes from 1px borders. Shadows are kept for floating layers only: menus, modals and toasts.

## Shared components

| Need | Class |
| --- | --- |
| Main action, one per screen | `.btn .btn-primary` |
| Other actions | `.btn-secondary` (outlined), `.btn-ghost`, `.btn-text` (text link) |
| Destructive action | `.btn-danger`, `.btn-danger-ghost`, `.menu-item.danger` |
| Card | `.panel` with `.panel-head`, `.panel-body` and `.panel-foot` |
| Input | `.form-label` and `.form-control` or `.form-select` |
| Badge | `.badge-dot` with a `.tone-*` class |
| Table | `.table` inside `.table-wrap` |
| Empty state | `<empty-state>`, which renders `.empty` |
| Loading | `.skeleton` |

## Access

- Every interactive element shows the teal focus outline when reached by keyboard.
- Controls are 40px high, and 44px on touch screens.
- Text contrast is at least 4.5:1 in both themes.
- Motion is short and explains a change: 300ms at most, and menus grow out of the button that opened them. It switches off when the device asks for reduced motion.
- Curves come from the tokens only: `--ease-out` for anything entering or leaving, `--ease-in-out` for movement on screen, and `--ease-drawer` for the mobile menu. Never `ease-in` or `transition: all`.
- Things people do many times a day don't animate: switching dashboard pages and showing empty search results are instant. Scroll reveals and entrances stay on the public pages.
