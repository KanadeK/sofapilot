# Security policy and threat boundary

## Supported version

Security fixes are applied to the latest `0.1.x` release.

## Threat model

The boundary is an untrusted local JSON scenario and caller-chosen output paths. SofaPilot does not make network requests, execute scenario content, load plugins, evaluate expressions, or run a shell. HTML and SVG labels are escaped before rendering; HTML reports contain no scripts or external assets.

To bound resource exhaustion, external scenarios cap `max_expanded_states` at 500,000 and the discretized state grid at 2,000,000 states. Numeric input must be finite; obstacle rectangles must stay inside the world; start and goal must align to the declared grid and pass semantic collision validation.

The CLI intentionally writes to report paths supplied by the caller. Treat those options like normal output-file arguments: do not point them at files you want to preserve.

## Not security claims

Collision results are planning evidence, not personal-safety, structural, or professional moving advice. The two-dimensional model excludes weight, balance, carriers, tilting, stairs, and ceiling clearance.

## Reporting a vulnerability

Open a private GitHub security advisory at `https://github.com/KanadeK/sofapilot/security/advisories/new`. Include the smallest reproducer, affected command, expected boundary, and observed impact. Do not include secrets or private floor plans in a public issue.

