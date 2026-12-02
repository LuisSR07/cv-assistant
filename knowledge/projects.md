# Projects

All projects are public on GitHub: https://github.com/LuisSR07

## CV Assistant (this assistant)

- An AI assistant embedded in Luis's portfolio that answers questions about his experience,
  using only a reviewed knowledge base.
- Python and FastAPI backend that calls the Anthropic Claude API, deployed on Vercel.
  The API key stays on the server; the backend adds rate limiting, input validation and
  restricted CORS.
- Built with test-driven development (pytest, Given/When/Then) and continuous integration
  with GitHub Actions.
- Code: https://github.com/LuisSR07/cv-assistant

## Smart Task Manager

- Python command-line app to manage tasks, with JSON persistence.
- Uses the OpenAI API to break down complex tasks into simple, actionable subtasks.
- Tested with pytest, using a mocked API client so the tests never call the real API.
- Code: https://github.com/LuisSR07/task-manager

## PedidoExpress, SOLID refactor

- TypeScript refactor of an online store's order service.
- Split into single-responsibility modules (SRP). New customer types, payment methods and
  invoice formats are added as new files, without editing existing code (OCP).
- Fixed a bug where exporting an invoice re-sent the confirmation email and stored the order
  again.
- Tested with Vitest using Given/When/Then tests.
- Code: https://github.com/LuisSR07/pedido-express

## Personal portfolio

- Personal website built from scratch with HTML, CSS and JavaScript, without frameworks.
- Responsive design, light and dark mode, accessibility features, deployed with GitHub Pages.
- Live: https://luissr07.github.io
- Code: https://github.com/LuisSR07/LuisSR07.github.io
